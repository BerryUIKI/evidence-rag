"""Verify the MuSiQue open-domain corpus (the MuSiQue analogue of B-BCP-04).

    ./.venv/Scripts/python.exe datasets/audit/checks/musique_corpus_mapping.py

WHAT IT CHECKS
--------------
D-028 built a deduplicated corpus from every split and indexed it. Two things now
have to be true before any experiment can use it:

1. **Every gold paragraph of every evaluation record is present in the corpus.**
   The MuSiQue analogue of BrowseComp-Plus's 100%-mapping criterion. A gold
   paragraph that cannot be located is a document that can never be retrieved,
   which caps coverage below 1.0 for that query in a way no analysis repairs.
2. **The supporting paragraph is *distinct* from the distractors** — i.e. the
   `is_supporting` flag in each record agrees with the decomposition's
   `paragraph_support_idx`. These are two independent annotations of the same
   thing, and if they disagree the gold set is ambiguous.

The second check is the more interesting one and was not planned. The dataset
carries `is_supporting` per paragraph *and* names supporting indices in the
decomposition; a corpus builder that trusted only one would inherit whatever the
other says. They are checked against each other here.

THE ANSWERABLE SUBTLETY
-----------------------
For an **unanswerable** record the decomposed support paragraphs are still present
in the corpus — MuSiQue withholds the *linking* evidence, not the entities. So the
correct assertion for those records is not "gold is retrievable" but "the record's
question has no supporting chain in this corpus", which is a different claim and
is not checkable by mapping alone. This script therefore maps the decomposed
paragraphs for both halves and reports them separately, rather than treating a
contrast record's successful mapping as a pass.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path


def stable_docid(title: str, text: str) -> str:
    h = hashlib.sha256(title.encode("utf-8"))
    h.update(b"\x00")
    h.update(text.encode("utf-8"))
    return "mq-" + h.hexdigest()[:16]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data-dir", default="C:/tmp/musique_full/data")
    p.add_argument("--index", default="C:/tmp/mq_index/bm25.sqlite")
    p.add_argument("--report", default="datasets/audit/reports/musique_corpus_mapping.json")
    args = p.parse_args(argv[1:])

    db = sqlite3.connect(args.index)
    corpus = {d for (d,) in db.execute("SELECT docid FROM documents")}
    db.close()
    print(f"corpus: {len(corpus)} documents")

    results: dict[str, dict] = {}
    total_failed = 0

    for split in ("full_dev", "full_train", "ans_dev", "ans_train"):
        # File names carry the v1.0 infix: musique_full_v1.0_dev.jsonl.
        kind, name = split.split("_", 1)
        path = Path(args.data_dir) / f"musique_{kind}_v1.0_{name}.jsonl"
        if not path.exists():
            print(f"skip {split}: {path} not found")
            continue

        gold_checked = gold_found = 0
        records = 0
        records_all_present = 0
        missing_examples: list[dict] = []
        supplementary = 0
        decomp_vs_flag_mismatch = 0
        flag_counts = Counter()
        null_steps_total = 0
        records_with_null_support = 0

        with path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                records += 1
                paras = rec.get("paragraphs") or []
                decomp = rec.get("question_decomposition") or []

                # The decomposition's own view of what supports the question.
                #
                # In an UNANSWERABLE record the support index is not omitted — it
                # is explicitly `null`. That is how MuSiQue encodes "this hop has
                # no supporting paragraph in the supplied list", and it is the
                # contrast mechanism itself. Counting a null as a missing index
                # would conflate "the dataset deliberately withholds support"
                # with "the corpus is incomplete", so nulls are separated here and
                # reported on their own.
                support_idx = set()
                null_steps = 0
                for st in decomp:
                    idx = st.get("paragraph_support_idx")
                    if idx is None:
                        null_steps += 1
                    else:
                        support_idx.add(idx)
                # The record's independent annotation.
                flag_idx = {i for i, para in enumerate(paras) if para.get("is_supporting")}
                flag_counts[len(flag_idx)] += 1
                null_steps_total += null_steps
                if null_steps:
                    records_with_null_support += 1

                if support_idx and flag_idx and support_idx != flag_idx:
                    decomp_vs_flag_mismatch += 1

                present_all = True
                for i in support_idx:
                    if i >= len(paras):
                        present_all = False
                        continue
                    para = paras[i]
                    gold_checked += 1
                    if stable_docid(para["title"], para["paragraph_text"]) in corpus:
                        gold_found += 1
                    else:
                        present_all = False
                        if len(missing_examples) < 10:
                            missing_examples.append(
                                {"id": rec["id"], "idx": i, "title": para["title"]}
                            )
                if present_all and support_idx:
                    records_all_present += 1

                # Are support paragraphs counted in the distractor pool?
                supplementary += sum(1 for p in paras if p.get("is_supporting"))

        coverage = gold_found / gold_checked if gold_checked else None
        results[split] = {
            "records": records,
            "gold_paragraphs_checked": gold_checked,
            "gold_paragraphs_found": gold_found,
            "coverage": round(coverage, 6) if coverage is not None else None,
            "records_with_all_gold_present": records_all_present,
            "missing_examples": missing_examples,
            "decomposition_vs_is_supporting_flag_mismatches": decomp_vs_flag_mismatch,
            "records_with_null_support_idx": records_with_null_support,
            "null_support_steps": null_steps_total,
            "is_supporting_count_distribution": dict(sorted(flag_counts.items())),
        }
        if coverage is not None and coverage < 1.0:
            total_failed += 1

        print(f"\n=== {split} ===")
        print(f"  records {records}")
        print(f"  gold paragraphs {gold_found}/{gold_checked} "
              f"coverage={coverage}")
        print(f"  records with all gold present: {records_all_present}/{records}")
        print(f"  decomposition vs is_supporting mismatches: {decomp_vs_flag_mismatch}")
        print(f"  records with a null support idx: {records_with_null_support} "
              f"({null_steps_total} steps)")
        print(f"  is_supporting count distribution: {dict(sorted(flag_counts.items()))}")
        for m in missing_examples[:3]:
            print(f"    missing: {m}")

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nreport written to {out}")
    return 0 if total_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
