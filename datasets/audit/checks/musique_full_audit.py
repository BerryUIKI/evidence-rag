"""MuSiQue-Full audit — the contrast question structure (Gate 2b, B-MQ-04).

    ./.venv/Scripts/python.exe datasets/audit/checks/musique_full_audit.py

WHY THIS FILE EXISTS APART FROM musique_audit.py
-----------------------------------------------
`musique_audit.py` audits the Ans distribution, which has **zero unanswerable
records** — every one of its 22,355 records is `answerable: true`. Gate 2b's third
criterion requires unanswerable contrast questions to be identifiable and
excluded from answer-EM evaluation, and MuSiQue-Ans cannot satisfy it because it
contains none.

`musique_full_v1.0_*.jsonl` is shipped in the same archive and does contain them.
This checks that they are identifiable, that they pair with their answerable
counterparts, and what the pairing means for evaluation.

THE STRUCTURE, MEASURED
-----------------------
Every Full record's id also appears in Ans. Full has each id **twice**: once with
`answerable: true` and once with `answerable: false`, and the two records of a
pair have the **same question text and the same answer string**.

That last point is what makes a contrast question what it is. The question is not
answerable *from the paragraph list the dataset supplies*; the corpus does not
contain the supporting evidence. The answer field still names what the answer
*would* be. This is a deliberately adversarial construction: the system must
decline rather than produce the stored answer.

**That has a direct consequence for evaluation** which this audit exists to
surface: an answer-EM metric that ignores `answerable` would score a
correctly-declined unanswerable question as WRONG, because the reference answer is
present. The exclusion is not a nicety — it is load-bearing.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

SPLITS = ("dev", "train", "test")


def load(path: Path) -> list[dict]:
    out = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def audit_split(records: list[dict]) -> dict:
    # The test split ships with no labels at all — only id, paragraphs and
    # question. That is a finding, not a parsing problem: an evaluation on
    # MuSiQue test cannot compute answer EM or the answerable exclusion.
    if records and "answerable" not in records[0]:
        return {
            "records": len(records),
            "labelled": False,
            "fields": sorted(records[0].keys()),
            "note": "no answerable/answer/decomposition labels; evaluation-only "
                    "fields are absent from this split",
        }

    by_id: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        by_id[r["id"]].append(r)

    paired = {k: v for k, v in by_id.items() if len(v) == 2}
    unpaired = {k: v for k, v in by_id.items() if len(v) != 2}

    per_pair_ok = 0
    pairs_with_one_answerable = 0
    pairs_same_question = 0
    pairs_same_answer = 0
    decomp_failures = []
    contrast_minus_answer_identical = 0

    for rid, group in paired.items():
        flags = sorted(r["answerable"] for r in group)
        if flags == [False, True]:
            pairs_with_one_answerable += 1
        if group[0]["question"] == group[1]["question"]:
            pairs_same_question += 1
        if group[0].get("answer") == group[1].get("answer"):
            pairs_same_answer += 1

        for r in group:
            d = r.get("question_decomposition")
            if not (isinstance(d, list) and d and all(
                {"id", "question", "answer", "paragraph_support_idx"} <= set(st)
                for st in d
            )):
                decomp_failures.append(rid)
                break
        else:
            per_pair_ok += 1

        # Do the two decompositions differ at all? If they are byte-identical, the
        # contrast question is purely a flag and carries no structural signal of
        # its own — which matters for whether `depends_on` can represent it.
        if (group[0]["question_decomposition"] == group[1]["question_decomposition"]):
            contrast_minus_answer_identical += 1

    hop_ans = Counter()
    hop_contrast = Counter()
    for r in records:
        (hop_ans if r["answerable"] else hop_contrast)[len(r["question_decomposition"])] += 1

    return {
        "records": len(records),
        "labelled": True,
        "distinct_ids": len(by_id),
        "answerable_true": sum(1 for r in records if r["answerable"] is True),
        "answerable_false": sum(1 for r in records if r["answerable"] is False),
        "ids_appearing_twice": len(paired),
        "ids_not_appearing_twice": len(unpaired),
        "pairs_with_exactly_one_answerable": pairs_with_one_answerable,
        "pairs_identical_question_text": pairs_same_question,
        "pairs_identical_answer_string": pairs_same_answer,
        "pairs_identical_decomposition": contrast_minus_answer_identical,
        "pairs_with_parseable_decompositions": per_pair_ok,
        "decomposition_failures": decomp_failures[:10],
        "hop_distribution_answerable": dict(sorted(hop_ans.items())),
        "hop_distribution_unanswerable": dict(sorted(hop_contrast.items())),
    }


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data-dir", default="C:/tmp/musique_full/data")
    p.add_argument("--report", default="datasets/audit/reports/musique_full_audit.json")
    args = p.parse_args(argv[1:])

    report: dict = {
        "dataset": "MuSiQue-Full v1.0 (official archive, CC BY 4.0)",
        "source": "https://github.com/StonyBrookNLP/musique -> download_data.sh",
        "note": "MuSiQue-Full contains each question twice: answerable and its "
                "contrast counterpart, with identical question text and answer "
                "string. See the module docstring for why that makes the "
                "answerable exclusion load-bearing.",
    }

    failures = 0
    for split in SPLITS:
        path = Path(args.data_dir) / f"musique_full_v1.0_{split}.jsonl"
        if not path.exists():
            print(f"skip {split}: {path} not found")
            continue
        result = audit_split(load(path))
        report[split] = result
        print(f"\n=== Full {split} ===")
        if not result.get("labelled", True):
            print(f"  records {result['records']}  UNLABELLED")
            print(f"  fields: {result['fields']}")
            print(f"  {result['note']}")
            continue
        print(f"  records {result['records']}  distinct ids {result['distinct_ids']}")
        print(f"  answerable {result['answerable_true']} / "
              f"unanswerable {result['answerable_false']}")
        print(f"  ids appearing exactly twice: {result['ids_appearing_twice']}")
        print(f"  pairs with exactly one answerable: "
              f"{result['pairs_with_exactly_one_answerable']}")
        print(f"  pairs with identical question text: "
              f"{result['pairs_identical_question_text']}")
        print(f"  pairs with identical answer string: "
              f"{result['pairs_identical_answer_string']}")
        print(f"  pairs with identical decomposition: "
              f"{result['pairs_identical_decomposition']}")
        print(f"  decomposition failures: {len(result['decomposition_failures'])}")
        print(f"  hop dist answerable:   {result['hop_distribution_answerable']}")
        print(f"  hop dist unanswerable: {result['hop_distribution_unanswerable']}")
        failures += len(result["decomposition_failures"])
        if result["ids_not_appearing_twice"]:
            print(f"  WARNING: {result['ids_not_appearing_twice']} ids are not paired")

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nreport written to {out}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
