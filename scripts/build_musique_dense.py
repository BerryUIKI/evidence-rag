"""Export the MuSiQue corpus to parquet for the dense indexer, then build embeddings.

    ./.venv-gpu/Scripts/python.exe scripts/build_musique_dense.py

`scripts/build_dense_index.py` reads a directory of parquet shards because that is
how the BrowseComp-Plus corpus arrives. MuSiQue's corpus exists only as the SQLite
table this project built. Rather than teach the dense builder a second input shape,
this script writes the one-shard parquet it expects — so both corpora go through the
same embedding path and their vectors are comparable by construction.
"""

from __future__ import annotations

import argparse
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--index", default="C:/tmp/mq_index/bm25.sqlite")
    p.add_argument("--shard-dir", default="C:/tmp/mq_paras")
    p.add_argument("--out-dir", default="C:/tmp/mq_index")
    p.add_argument("--skip-dense", action="store_true")
    args = p.parse_args(argv[1:])

    shard_dir = Path(args.shard_dir)
    shard_dir.mkdir(parents=True, exist_ok=True)
    target = shard_dir / "part-00000.parquet"

    t0 = time.time()
    db = sqlite3.connect(args.index)
    rows = db.execute("SELECT docid, text FROM documents").fetchall()
    db.close()

    table = pa.table(
        {"docid": [r[0] for r in rows], "text": [r[1] for r in rows]}
    )
    pq.write_table(table, target, row_group_size=8192)
    print(f"exported {len(rows)} paragraphs to {target} in {time.time()-t0:.0f}s")

    if args.skip_dense:
        return 0

    cmd = [
        sys.executable,
        str(Path(__file__).with_name("build_dense_index.py")),
        "--corpus-dir", str(shard_dir),
        "--out-dir", args.out_dir,
    ]
    print("building dense embeddings:", " ".join(cmd), flush=True)
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
