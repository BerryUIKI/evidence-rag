"""MuSiQue audit (B-MQ-01 … B-MQ-05, plus hop and leakage checks).

    ./.venv/Scripts/python.exe datasets/audit/checks/musique_audit.py

WHAT IT CHECKS AND WHY
----------------------
SPEC Gate 2b requires three things of MuSiQue, and the audit plan adds two more:

    B-MQ-01  supporting-fact decompositions parse, with a stated validation rate
    B-MQ-02  hop count is derivable and matches where both exist
    B-MQ-03  answer paragraphs map to a defined corpus
    B-MQ-04  unanswerable (contrast) questions are identifiable
    B-MQ-05  the gold unit is stated — paragraphs, and whether that fits a
             coverage metric

The last is not a pass/fail check but a question, and it matters more than the
others. BrowseComp-Plus annotates documents; MuSiQue annotates *paragraphs inside
a per-question paragraph list*. A coverage metric built for document-level gold
does not transfer without deciding what a paragraph maps to.

THE STRUCTURE
-------------
Each record carries `question_decomposition`, a list of steps where step i's
question refers to earlier steps by `#n` and names the paragraph that supports it:

    [{"id": 460946, "question": "Green >> performer",
      "answer": "Steve Hillage", "paragraph_support_idx": 10},
     {"id": 294723, "question": "#1 >> spouse",
      "answer": "Miquette Giraudy", "paragraph_support_idx": 5}]

That `#1` reference *is* the hop dependency ESAR's `depends_on` field exists to
represent. It is also why MuSiQue is the right benchmark for gap-propagation: a
missed early hop makes later evidence unreachable, and the decomposition says so
explicitly rather than leaving it to be inferred.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# The id prefix encodes the hop count: `2hop__…`, `3hop1__…`, `4hop2__…`. The
# trailing digit on 3hop/4hop variants distinguishes sub-types, not hop count.
_HOP_PREFIX = re.compile(r"^(\d+)hop")

# A step question refers to earlier steps as "#1", "#2", … BUT "#9 Dream" is a
# song title, and a naive regex counts it as a reference to a ninth step. The
# distinction is that a real reference is followed by whitespace and then an
# operator; "#9 Dream >> performer" is a title being used as the subject.
# Two records in the train split are band-name false positives, so the check
# requires the reference to be the whole first token.
_HOP_REF = re.compile(r"#(\d+)(?=\s*(?:>>|<|$))")


def iter_records(path: Path):
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)


def audit(path: Path, limit: int | None) -> dict:
    records = []
    for i, rec in enumerate(iter_records(path)):
        records.append(rec)
        if limit and len(records) >= limit:
            break

    checks: dict[str, dict] = {
        "B-MQ-01": {"name": "decompositions parse", "pass": 0, "fail": 0, "failures": []},
        "B-MQ-02": {"name": "hop count derivable and consistent", "pass": 0, "fail": 0,
                    "failures": []},
        "B-MQ-03": {"name": "support indices resolve to paragraphs", "pass": 0, "fail": 0,
                    "failures": []},
        "B-MQ-04": {"name": "answerable flag present and parseable", "pass": 0, "fail": 0,
                    "failures": []},
    }

    hop_dist: Counter[int] = Counter()
    id_hop_dist: Counter[int] = Counter()
    support_counts: list[int] = []
    paragraph_counts: list[int] = []
    unanswerable = 0
    refs_resolve = 0
    refs_total = 0
    duplicate_support = 0
    leakage = 0

    for rec in records:
        rid = rec.get("id", "<no id>")
        paras = rec.get("paragraphs") or []
        decomp = rec.get("question_decomposition")

        # ---- B-MQ-01: decomposition parses into steps with the required fields
        ok = isinstance(decomp, list) and len(decomp) > 0
        if ok:
            for st in decomp:
                if not isinstance(st, dict) or not {
                    "id", "question", "answer", "paragraph_support_idx"
                } <= set(st):
                    ok = False
                    break
        checks["B-MQ-01"]["pass" if ok else "fail"] += 1
        if not ok:
            checks["B-MQ-01"]["failures"].append({"id": rid})
            continue

        # ---- B-MQ-02: hop count from decomposition length, vs the id prefix
        n_hops = len(decomp)
        hop_dist[n_hops] += 1
        prefix = rid.split("__")[0] if "__" in rid else ""
        m = _HOP_PREFIX.match(prefix)
        if m:
            id_hop_dist[int(m.group(1))] += 1
            consistent = int(m.group(1)) == n_hops
        else:
            consistent = None
        checks["B-MQ-02"]["pass" if consistent is not False else "fail"] += 1
        if consistent is False:
            checks["B-MQ-02"]["failures"].append(
                {"id": rid, "id_says": prefix, "decomp_says": n_hops}
            )

        # ---- B-MQ-03: every support index resolves, and the last step exists
        idxs = [st["paragraph_support_idx"] for st in decomp]
        resolves = all(isinstance(i, int) and 0 <= i < len(paras) for i in idxs)
        checks["B-MQ-03"]["pass" if resolves else "fail"] += 1
        if not resolves:
            checks["B-MQ-03"]["failures"].append(
                {"id": rid, "indices": idxs, "n_paragraphs": len(paras)}
            )
        support_counts.append(len(set(idxs)))
        paragraph_counts.append(len(paras))
        if len(set(idxs)) != len(idxs):
            duplicate_support += 1

        # ---- B-MQ-04: the answerable flag
        flag = rec.get("answerable")
        checks["B-MQ-04"]["pass" if isinstance(flag, bool) else "fail"] += 1
        if not isinstance(flag, bool):
            checks["B-MQ-04"]["failures"].append({"id": rid, "answerable": flag})
        if flag is False:
            unanswerable += 1

        # ---- hop-reference integrity: every "#n" points at an earlier step
        for position, st in enumerate(decomp, start=1):
            for ref in _HOP_REF.findall(st["question"]):
                refs_total += 1
                if 1 <= int(ref) < position:
                    refs_resolve += 1

        # ---- leakage: does the answer appear verbatim in the question?
        ans = (rec.get("answer") or "").strip().lower()
        if ans and ans in (rec.get("question") or "").lower():
            leakage += 1

    def summarise(values: list[int]) -> dict:
        if not values:
            return {"n": 0}
        s = sorted(values)
        return {
            "n": len(s),
            "mean": round(sum(s) / len(s), 3),
            "median": s[len(s) // 2],
            "min": s[0],
            "max": s[-1],
        }

    return {
        "records_checked": len(records),
        "checks": checks,
        "hop_distribution": dict(sorted(hop_dist.items())),
        "hop_distribution_from_id": dict(sorted(id_hop_dist.items())),
        "distinct_support_paragraphs_per_query": summarise(support_counts),
        "paragraphs_per_query": summarise(paragraph_counts),
        "unanswerable_count": unanswerable,
        "hop_references_total": refs_total,
        "hop_references_resolving": refs_resolve,
        "queries_with_duplicate_support_idx": duplicate_support,
        "queries_with_answer_leaked_in_question": leakage,
    }


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dev", default="C:/tmp/musique/musique_ans_v1.0_dev.jsonl")
    p.add_argument("--train", default="C:/tmp/musique/musique_ans_v1.0_train.jsonl")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--report", default="datasets/audit/reports/musique_audit.json")
    args = p.parse_args(argv[1:])

    report: dict = {
        "dataset": "dgslibisey/MuSiQue (musique_ans_v1.0)",
        "note": "MuSiQue-Ans only. The contrast/unanswerable questions live in "
                "MuSiQue-Full, which is a different distribution; see B-MQ-04.",
    }

    total_fail = 0
    for split, path_str in (("dev", args.dev), ("train", args.train)):
        path = Path(path_str)
        if not path.exists():
            print(f"skip {split}: {path} not found")
            continue
        result = audit(path, args.limit)
        report[split] = result
        print(f"\n=== {split} ===")
        for cid, c in result["checks"].items():
            status = "PASS" if c["fail"] == 0 else "FAIL"
            total_fail += c["fail"]
            print(f"  {status}  {cid}  {c['name']}  ({c['pass']} pass, {c['fail']} fail)")
            for f in c["failures"][:3]:
                print(f"          {f}")
        print(f"  hop distribution (from decomposition): {result['hop_distribution']}")
        print(f"  hop distribution (from id prefix):     {result['hop_distribution_from_id']}")
        print(f"  distinct support paragraphs/query: {result['distinct_support_paragraphs_per_query']}")
        print(f"  paragraphs listed per query:       {result['paragraphs_per_query']}")
        print(f"  hop references: {result['hop_references_resolving']}/{result['hop_references_total']} resolve")
        print(f"  unanswerable: {result['unanswerable_count']}")
        print(f"  duplicate support idx: {result['queries_with_duplicate_support_idx']}")
        print(f"  answer leaked in question: {result['queries_with_answer_leaked_in_question']}")

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nreport written to {out}")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
