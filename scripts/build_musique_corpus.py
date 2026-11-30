"""Build the open-domain MuSiQue corpus (D-028).

    ./.venv/Scripts/python.exe scripts/build_musique_corpus.py

WHAT THIS PRODUCES
------------------
MuSiQue ships as a reading task: each question carries its own ~20 paragraphs and
the gold is ~2.65 of them. That is not comparable to BrowseComp-Plus, where
retrieval searches a shared corpus. D-028 decided to construct the shared corpus.

Steps:

1. Read **every split** (Ans dev/train, Full dev/train) — test is unlabelled but
   its paragraphs still contribute to the corpus, which is correct: a corpus is a
   corpus regardless of whether its sentences appear in an evaluation question.
2. Deduplicate paragraphs by `(title, paragraph_text)`.
   This matters more than it looks: without it the same paragraph carries a
   different index in every question that cites it, so "retrieve this paragraph"
   has multiple valid answers and coverage is undefined.
3. Assign a stable docid derived from the dedup key, so a rebuild produces the
   same ids and the same keys hash identically.
4. Index with the same `BM25Store` the BrowseComp-Plus corpus uses.

WHY ALL SPLITS AND NOT JUST DEV
-------------------------------
Using only dev's paragraphs would put every paragraph in the corpus because some
question needs it. There would be **no genuine distractors**, and retrieval would
look easier than it is. BrowseComp-Plus already carries a construction-bias
caution (SPEC §5.9); adding a second, larger one here would be careless.

The corpus is therefore built over every paragraph the dataset contains, and dev's
gold is a subset of it — which is exactly the structure an open-domain task has.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evidence_rag.adapters.bm25_store import BM25Store  # noqa: E402

SPLITS = {
    "ans_dev": "musique_ans_v1.0_dev.jsonl",
    "ans_train": "musique_ans_v1.0_train.jsonl",
    "ans_test": "musique_ans_v1.0_test.jsonl",
    "full_dev": "musique_full_v1.0_dev.jsonl",
    "full_train": "musique_full_v1.0_train.jsonl",
    "full_test": "musique_full_v1.0_test.jsonl",
}


def stable_docid(title: str, text: str) -> str:
    """A docid derived from content, so rebuilds are byte-identical."""
    h = hashlib.sha256(title.encode("utf-8"))
    h.update(b"\x00")
    h.update(text.encode("utf-8"))
    return "mq-" + h.hexdigest()[:16]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data-dir", default="C:/tmp/musique_full/data")
    p.add_argument("--out", default="C:/tmp/mq_index/bm25.sqlite")
    p.add_argument("--manifest", default="datasets/audit/reports/musique_corpus_manifest.json")
    args = p.parse_args(argv[1:])

    data = Path(args.data_dir)
    seen: dict[str, tuple[str, str]] = {}  # docid -> (title, text)
    per_split: dict[str, dict] = {}
    t0 = time.time()

    for name, filename in SPLITS.items():
        path = data / filename
        if not path.exists():
            print(f"skip {name}: not found")
            continue
        slots = added = 0
        records = 0
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                records += 1
                for para in rec.get("paragraphs") or []:
                    slots += 1
                    key = stable_docid(para["title"], para["paragraph_text"])
                    if key not in seen:
                        seen[key] = (para["title"], para["paragraph_text"])
                        added += 1
        per_split[name] = {
            "records": records,
            "paragraph_slots": slots,
            "new_distinct": added,
            "cumulative_distinct": len(seen),
        }
        print(f"  {name:12} records {records:6}  slots {slots:7}  "
              f"new {added:6}  total {len(seen):7}", flush=True)

    print(f"\n{len(seen)} distinct paragraphs after dedup "
          f"({time.time()-t0:.0f}s to read)")

    # Index. Text is prefixed with the title so BM25 can match on it — the
    # paragraph body alone often omits the article's subject, and a query naming
    # the entity should be able to find it.
    def documents():
        for docid, (title, text) in seen.items():
            yield {"docid": docid, "text": f"{title}\n{text}", "url": ""}

    store = BM25Store(args.out)
    n = store.build(documents())
    total = store.count()
    store.close()
    print(f"indexed {n} documents, count {total}")

    manifest = {
        "dataset": "MuSiQue v1.0 (Ans + Full, all splits)",
        "licence": "CC BY 4.0",
        "dedup_key": "(title, paragraph_text)",
        "docid_scheme": "mq-<sha256(title \\0 text)[:16]>",
        "distinct_paragraphs": len(seen),
        "indexed": total,
        "per_split": per_split,
        "index_path": args.out,
        "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    out = Path(args.manifest)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"manifest written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
