"""SQLite-backed document store with an FTS5 BM25 index (ADR-003).

Why SQLite and FTS5: the corpus is 100,195 documents / 1.76 GB compressed, the
machine has 17.6 GB of free RAM, and sqlite3 3.50.4 ships with FTS5 compiled in.
That means BM25 needs no dependency and no separate service, and the whole index
is one file that can be backed up and moved.

Document-level only. `terminology.md` records that "evidence item" currently means
"document"; chunking is deferred and would be a separate ADR (see ADR-003).

The corpus-side docids are plaintext — only the query side of BrowseComp-Plus is
obfuscated — so nothing here decodes anything. That finding is D-019.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from evidence_rag.core.types import Document, ScoredDocid

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    docid TEXT PRIMARY KEY,
    text  TEXT NOT NULL,
    url   TEXT
);

CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
    text,
    content='documents',
    content_rowid='rowid',
    tokenize='porter unicode61'
);
"""


class BM25Store:
    """A document store whose retriever is FTS5's BM25.

    Construction is cheap; `build` is the expensive path and is resumable in the
    sense that inserting an existing docid replaces nothing (INSERT OR IGNORE) —
    rebuilding is a full delete rather than an incremental merge, because an
    incremental merge would silently mix two tokenisers' statistics.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path)
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    # ---- build -----------------------------------------------------------

    def build(self, batches, *, total_hint: int | None = None) -> int:
        """Index documents from an iterable of (docid, text, url) tuples or dicts.

        Returns the number of documents indexed. Prints progress every 20k so a
        long build is observable.
        """
        cur = self._conn
        cur.execute("DELETE FROM documents")
        cur.execute("DELETE FROM documents_fts")
        cur.commit()

        count = 0
        rows: list[tuple[str, str, str]] = []
        for item in batches:
            if isinstance(item, dict):
                rows.append((item["docid"], item["text"], item.get("url") or ""))
            else:
                rows.append((item[0], item[1], item[2] or ""))
            if len(rows) >= 5000:
                count += self._insert(rows)
                rows.clear()
                print(f"  indexed {count} documents", flush=True)
        if rows:
            count += self._insert(rows)

        cur.execute("INSERT INTO documents_fts(documents_fts) VALUES('optimize')")
        cur.commit()
        self._conn.execute("ANALYZE")
        self._conn.commit()
        return count

    def _insert(self, rows: list[tuple[str, str, str]]) -> int:
        self._conn.executemany(
            "INSERT OR IGNORE INTO documents(docid, text, url) VALUES (?, ?, ?)",
            rows,
        )
        self._conn.executemany(
            "INSERT INTO documents_fts(rowid, text) "
            "SELECT rowid, text FROM documents WHERE docid = ?",
            [(r[0],) for r in rows],
        )
        self._conn.commit()
        return len(rows)

    # ---- query -----------------------------------------------------------

    def search(self, query: str, k: int) -> list[ScoredDocid]:
        """Return up to k scored docids, higher score = better.

        FTS5's `bm25()` returns a *negative* number where more negative is better.
        It is negated here so that every adapter in the project speaks the same
        convention (`ScoredDocid.score` is higher-is-better), which the hybrid
        fusion in B3 depends on.
        """
        sql = (
            "SELECT d.docid, -bm25(documents_fts) AS score "
            "FROM documents_fts "
            "JOIN documents d ON d.rowid = documents_fts.rowid "
            "WHERE documents_fts MATCH ? "
            "ORDER BY score DESC "
            "LIMIT ?"
        )
        try:
            rows = self._conn.execute(sql, (_fts_query(query), k)).fetchall()
        except sqlite3.OperationalError:
            # A malformed MATCH (unbalanced quotes, lone operator) is a query
            # problem, not a store problem. Return nothing rather than raising:
            # the calibration records zero results, which is a measurable outcome.
            return []
        return [ScoredDocid(docid=docid, score=float(score)) for docid, score in rows]

    def fetch(self, docids: list[str]) -> list[Document]:
        if not docids:
            return []
        placeholders = ",".join("?" * len(docids))
        rows = self._conn.execute(
            f"SELECT docid, text, url FROM documents WHERE docid IN ({placeholders})",
            docids,
        ).fetchall()
        by_id = {r[0]: Document(docid=r[0], text=r[1], url=r[2] or None) for r in rows}
        return [by_id[d] for d in docids if d in by_id]

    # ---- introspection ---------------------------------------------------

    def count(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]

    def close(self) -> None:
        self._conn.close()


# FTS5 treats a bare space-separated query as an implicit AND, so a long
# paraphrase becomes "every token must appear" and returns nothing. Joining with
# OR fixes the zero hits and creates a worse problem: the first eight common
# tokens of a BrowseComp-Plus query ("In", "2022", "an", "article", "was", ...)
# match 99,296 of 100,195 documents, so ranking has to score nearly the whole
# corpus and a single query takes ~90 seconds.
#
# The fix is the one IR-style retrieval has always used: drop stopwords, keep the
# content terms, and OR those. Measured on the probe queries, the top content
# tokens cut the candidate set by more than an order of magnitude.
#
# An earlier version used the implicit AND and measured 0.0000 recall on all 30
# smoke-test queries; the OR version fixed recall and took 90 s/query. Both
# failures were caught by a single smoke run and neither would have been visible
# in an aggregate.
_STOPWORDS = frozenset(
    """
    a an the and or but if then than that this these those of in on at to for from
    by with without into onto about above below over under between among during
    before after since until while as is are was were be been being am do does did
    doing has have had having i you he she it we they them him her its their our
    your my me us not no nor so such very can could should would will shall may
    might must there here where when who whom whose which what how why all any
    both each few more most other some only own same too also just then once
    """.split()
)
_RESERVED = set('":^*(){}[]')


def _content_terms(query: str, limit: int = 24) -> list[str]:
    """Quoted, de-stopworded, length-ordered content terms.

    Longer tokens first: in English, length is a crude but effective proxy for
    specificity, and the candidate set is what this list controls. Capped at
    `limit` because FTS5's cost grows with the number of top-level OR branches.
    """
    seen: set[str] = set()
    terms: list[str] = []
    for raw in query.split():
        token = "".join(ch for ch in raw if ch not in _RESERVED and ch.isprintable())
        token = token.strip(".,;:!?'-()\"")
        if len(token) < 3 or token.lower() in _STOPWORDS:
            continue
        low = token.lower()
        if low in seen:
            continue
        seen.add(low)
        terms.append(token)
    terms.sort(key=len, reverse=True)
    return terms[:limit]


def _fts_query(query: str) -> str:
    terms = _content_terms(query)
    return " OR ".join(f'"{t}"' for t in terms) if terms else '""'
