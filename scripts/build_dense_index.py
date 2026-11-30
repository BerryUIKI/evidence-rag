"""Build the dense embedding index on GPU (D-021, D-022).

    ./.venv-gpu/Scripts/python.exe scripts/build_dense_index.py

Output is two files under `--out-dir`:

    dense.npy     float32 array, shape (N, 384), L2-normalised rows
    dense.json    {"docids": [...], "model": ..., "dim": 384, "count": N,
                   "build_seconds": ..., "throughput": ...}

WHY NOT SQLITE
--------------
The first three attempts stored vectors in SQLite and were write-bound, not
compute-bound: the GPU encoded at 2,645 docs/s in isolation, and the insert path
absorbed about 80–130 docs/s. Three successive fixes each helped and none fixed it:

  v1  default journal mode, one commit per 2,048 rows    ~80/s, degrading
  v2  WAL + synchronous=OFF                              ~130/s, degrading
  v3  no primary key during bulk load                    ~130/s, degrading

The degradation was the tell: throughput fell monotonically as the table grew,
which is a per-row cost, not a per-batch one. A 100,195 × 384 float32 array is
**154 MB** — it fits in RAM without thought, and an in-memory numpy array has no
per-row cost to degrade.

So the index is a numpy array plus a JSON list of docids. Loading is
`np.load` + `json.load`, which is faster than any SQLite read as well.

The BM25 index stays in SQLite: FTS5 is doing real work there and 4.4 GB will not
fit comfortably beside everything else in a 17.6 GB budget.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--corpus-dir", default="C:/tmp/bcp_corpus/data")
    p.add_argument("--out-dir", default="C:/tmp/bcp_index")
    p.add_argument("--model", default=MODEL)
    p.add_argument("--device", default="cuda")
    p.add_argument("--batch-size", type=int, default=1024)
    p.add_argument(
        "--max-chars",
        type=int,
        default=1000,
        help="Truncate each document to this many characters before encoding. "
             "The model reads 256 tokens (~1,000 chars) and discards the rest.",
    )
    args = p.parse_args(argv[1:])

    import torch
    from sentence_transformers import SentenceTransformer

    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("cuda requested but unavailable; use --device cpu")

    model = SentenceTransformer(args.model, device=args.device)
    dim = model.get_sentence_embedding_dimension()
    print(f"model {args.model} on {args.device}, dim={dim}", flush=True)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    def iter_docs():
        for shard in sorted(Path(args.corpus_dir).glob("*.parquet")):
            for batch in pq.ParquetFile(shard).iter_batches(
                batch_size=4096, columns=["docid", "text"]
            ):
                yield from zip(batch.column(0).to_pylist(), batch.column(1).to_pylist())

    t0 = time.time()
    docids: list[str] = []
    chunks: list[np.ndarray] = []
    pending_ids: list[str] = []
    pending_text: list[str] = []

    def flush() -> None:
        if not pending_text:
            return
        # Pre-truncate before tokenisation. The model's max_seq_length is 256
        # tokens, so tokens past that are computed and thrown away. Real
        # BrowseComp-Plus documents average 3,315 words and reach 308,032, so the
        # wasted work was enormous: measured 127 docs/s on full text against
        # 851 docs/s when truncated to 1,000 characters first — 6.7x, for
        # identical embeddings. See D-022.
        vecs = model.encode(
            [t[: args.max_chars] for t in pending_text],
            batch_size=256,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        chunks.append(np.asarray(vecs, dtype=np.float32))
        docids.extend(pending_ids)
        pending_ids.clear()
        pending_text.clear()
        elapsed = time.time() - t0
        print(f"  {len(docids)} docs  {len(docids)/elapsed:.0f}/s", flush=True)

    for docid, text in iter_docs():
        pending_ids.append(docid)
        pending_text.append(text)
        if len(pending_text) >= args.batch_size:
            flush()
    flush()

    matrix = np.vstack(chunks)
    del chunks

    np.save(out / "dense.npy", matrix)
    (out / "dense.json").write_text(
        json.dumps(
            {
                "model": args.model,
                "dim": dim,
                "count": len(docids),
                "docids": docids,
                "build_seconds": round(time.time() - t0, 1),
                "throughput": round(len(docids) / (time.time() - t0), 1),
                "normalised": True,
                "truncation": f"first {args.max_chars} characters per document; "
                              "the model reads 256 tokens (~1,000 chars), so this "
                              "is the whole of what it sees. See D-022.",
            }
        ),
        encoding="utf-8",
    )

    elapsed = time.time() - t0
    print(f"DONE {len(docids)} docs in {elapsed:.0f}s ({len(docids)/elapsed:.0f}/s)")
    print(f"matrix {matrix.shape} {matrix.nbytes/1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
