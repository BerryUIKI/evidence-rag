"""MuSiQue endpoint calibration (SPEC §11 Task 7, applied to the second benchmark).

    ./.venv-gpu/Scripts/python.exe experiments/calibration/musique_calibration.py

WHY A SEPARATE SCRIPT
---------------------
`endpoint_calibration.py` reads BrowseComp-Plus records: a `query` field obfuscated
with the benchmark canary, and `gold_docs` naming docids directly. MuSiQue has
neither. Its question is plaintext and its gold is a set of **paragraph indices into
a per-question list**, which must be resolved to corpus docids through the same
`(title, paragraph_text)` key the corpus was built with (D-029).

Everything downstream of that — B1, B3, RRF fusion, the coverage formula, the
three-band gate — is identical, and deliberately so. Two benchmarks measured by two
different procedures would not be comparable even after being reported separately.

THE ANSWERABLE FILTER
---------------------
Only `answerable: true` records are calibrated. A contrast question has null support
indices by construction (D-029), so it has no gold set and coverage is undefined for
it — including it would drag every mean toward zero for a reason that is not
retrieval quality.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evidence_rag.adapters.bm25_store import BM25Store  # noqa: E402

KS = (5, 10, 20, 50, 100)
DEFAULT_REPORT = Path("datasets/audit/reports/musique_endpoint_calibration.json")


def stable_docid(title: str, text: str) -> str:
    h = hashlib.sha256(title.encode("utf-8"))
    h.update(b"\x00")
    h.update(text.encode("utf-8"))
    return "mq-" + h.hexdigest()[:16]


class DenseIndex:
    def __init__(self, out_dir: str, model_name: str, device: str = "cuda") -> None:
        from sentence_transformers import SentenceTransformer

        d = Path(out_dir)
        try:
            self.model = SentenceTransformer(model_name, device=device)
        except Exception:
            self.model = SentenceTransformer(model_name, device="cpu")
        self.matrix = np.load(d / "dense.npy")
        self.docids = json.loads((d / "dense.json").read_text(encoding="utf-8"))["docids"]

    def search(self, query: str, k: int) -> list[tuple[str, float]]:
        q = np.asarray(
            self.model.encode([query[:1000]], normalize_embeddings=True,
                              show_progress_bar=False)[0],
            dtype=np.float32,
        )
        scores = self.matrix @ q
        top = np.argpartition(-scores, min(k, len(scores) - 1))[:k]
        top = top[np.argsort(-scores[top])]
        return [(self.docids[i], float(scores[i])) for i in top]


def rrf_fuse(*rankings, k: int = 60):
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, (docid, _s) in enumerate(ranking, start=1):
            scores[docid] = scores.get(docid, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda kv: -kv[1])


def summarise(values: list[float]) -> dict:
    if not values:
        return {"n": 0}
    a = np.array(values, dtype=np.float64)
    return {
        "n": len(values),
        "mean": round(float(a.mean()), 6),
        "median": round(float(np.median(a)), 6),
        "std": round(float(a.std(ddof=1)) if len(a) > 1 else 0.0, 6),
        "frac_at_1.0": round(float((a == 1.0).mean()), 6),
        "frac_at_0.0": round(float((a == 0.0).mean()), 6),
    }


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data", default="C:/tmp/musique_full/data/musique_full_v1.0_dev.jsonl")
    p.add_argument("--bm25", default="C:/tmp/mq_index/bm25.sqlite")
    p.add_argument("--dense-dir", default="C:/tmp/mq_index")
    p.add_argument("--dense-model", default="sentence-transformers/all-MiniLM-L6-v2")
    p.add_argument("--no-dense", action="store_true")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--report", default=str(DEFAULT_REPORT))
    args = p.parse_args(argv[1:])

    corpus_ids = set()
    db = sqlite3.connect(args.bm25)
    for (d,) in db.execute("SELECT docid FROM documents"):
        corpus_ids.add(d)
    db.close()

    prepared = []
    skipped_unanswerable = skipped_null = 0
    with Path(args.data).open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if not rec.get("answerable"):
                skipped_unanswerable += 1
                continue
            paras = rec.get("paragraphs") or []
            gold = set()
            for st in rec.get("question_decomposition") or []:
                idx = st.get("paragraph_support_idx")
                if idx is None:
                    continue
                para = paras[idx]
                docid = stable_docid(para["title"], para["paragraph_text"])
                if docid in corpus_ids:
                    gold.add(docid)
            if not gold:
                skipped_null += 1
                continue
            prepared.append((rec["id"], rec["question"], gold))
            if args.limit and len(prepared) >= args.limit:
                break

    print(f"prepared {len(prepared)} answerable queries "
          f"(skipped {skipped_unanswerable} contrast, {skipped_null} with no mapped gold)")

    bm25 = BM25Store(args.bm25)
    dense = None if args.no_dense else DenseIndex(args.dense_dir, args.dense_model)

    results = {"B1": {k: [] for k in KS}}
    if dense:
        results["B3"] = {k: [] for k in KS}
    per_query = []
    t0 = time.time()

    for n, (qid, question, gold) in enumerate(prepared, start=1):
        depth = max(KS)
        bh = [(h.docid, h.score) for h in bm25.search(question, depth)]
        row = {"query_id": qid, "n_gold": len(gold)}
        for k in KS:
            results["B1"][k].append(len(gold & {d for d, _ in bh[:k]}) / len(gold))
        row["B1"] = {str(k): results["B1"][k][-1] for k in KS}

        if dense:
            dh = dense.search(question, depth)
            fused = rrf_fuse(bh, dh)
            for k in KS:
                results["B3"][k].append(len(gold & {d for d, _ in fused[:k]}) / len(gold))
            row["B3"] = {str(k): results["B3"][k][-1] for k in KS}
        per_query.append(row)

        if n % 100 == 0:
            print(f"  {n}/{len(prepared)}  {time.time()-t0:.0f}s", flush=True)

    bm25.close()

    gold_counts = [r["n_gold"] for r in per_query]
    cal = {
        "benchmark": "musique_full_dev (open-domain constructed corpus, D-029)",
        "queries_used": len(prepared),
        "contrast_records_skipped": skipped_unanswerable,
        "queries_without_mappable_gold": skipped_null,
        "gold_counts": summarise([float(g) for g in gold_counts]),
        "single_gold_fraction": round(
            sum(1 for g in gold_counts if g == 1) / len(gold_counts), 4) if gold_counts else None,
        "ks": list(KS),
        "conditions": {name: {str(k): summarise(v) for k, v in by_k.items()}
                       for name, by_k in results.items()},
        "per_query": per_query,
    }

    b3 = cal["conditions"].get("B3", {}).get("10", {}).get("mean")
    b1 = cal["conditions"]["B1"]["10"]["mean"]
    value = b3 if b3 is not None else b1
    basis = "B3" if b3 is not None else "B1"
    if value < 0.60:
        band, endpoint = "low", "gold_relative_coverage"
    elif value <= 0.85:
        band, endpoint = "middle", "budget_to_full_coverage"
    else:
        band, endpoint = "high", "efficiency_shift_to_musique"

    cal["gate"] = {"basis": basis, "value_at_k10": round(value, 6),
                   "band": band, "selected_endpoint": endpoint}

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cal, indent=2, ensure_ascii=False), encoding="utf-8")

    for name, by_k in cal["conditions"].items():
        print(f"\n  {name}:")
        for k in KS:
            s = by_k[str(k)]
            print(f"    K={k:3d} mean={s['mean']:.4f} at1.0={s['frac_at_1.0']:.2f} "
                  f"at0.0={s['frac_at_0.0']:.2f}")
    print(f"\n  gold per query: mean={cal['gold_counts']['mean']} "
          f"median={cal['gold_counts']['median']}")
    print(f"  single-gold fraction: {cal['single_gold_fraction']}")
    print(f"  GATE: {basis}@K=10 = {value:.4f} -> {band} -> {endpoint}")
    print(f"\nreport written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
