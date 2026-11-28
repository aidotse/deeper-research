"""Our SPECTER2 vectors, for the papers of a release that have an abstract but no vector from Semantic Scholar.

Usage:
    uv run --extra snapshot --extra embed python -m deeper_research.s2_embed queue RELEASE_DIR VECTORS_DIR
    uv run --extra snapshot --extra embed python -m deeper_research.s2_embed embed RELEASE_DIR VECTORS_DIR [--limit N]

`queue` writes `VECTORS_DIR/ours/<release>/queue.parquet`: the corpusid of each paper in the store
(`<release>/store/s2.duckdb`) with an abstract and no vector among `VECTORS_DIR/s2/<release>/*.ids.npy`
(deeper_research/s2_vectors.py), with its position in the order embedded: papers with an arXiv ID or the field Computer
Science first, then the rest, each newest first. The queue holds no text: sorting 23M abstracts with their positions
overran the server's memory. `embed` reads each paper's title and abstract from the store's lookup files
(deeper_research/s2_lookup.py), the next chunk's while the GPU embeds the current one, and works through the queue in
chunks of CHUNK papers, writing for chunk NNNN:

    NNNN.npy        the vectors, float16, one row of 768 per paper
    NNNN.ids.npy    their corpusids, int64
    NNNN.hash.npy   the first 8 bytes of the BLAKE2b hash of each paper's input text, uint64, so that an update can
                    tell a paper whose title or abstract has changed, and embed it again

Each chunk is renamed into place once complete, so a stopped run resumes with the next chunk not yet embedded; `--limit`
stops after N chunks. The input is the title, the tokenizer's separator and the abstract, at most 512 tokens, the
form the model was trained on: where Semantic Scholar has the abstract too, its vector and ours agree to a cosine of
1.0000 (docs/roadmap.md, `Local embeddings`). The model and adapter are pinned to the revisions below, and
`meta.json` records them with the library versions. Papers with neither a vector nor an abstract get none: a title-only
vector keeps about 30% of a paper's nearest neighbours.
"""

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from typing import Any

import numpy as np

from deeper_research.s2_lookup import Lookup

BASE = "allenai/specter2_base"
BASE_REVISION = "3447645e1def9117997203454fa4495937bfbd83"
ADAPTER = "allenai/specter2"
ADAPTER_REVISION = "2081559630a80fc5851d8f798a05ba81e9468089"
MAX_TOKENS = 512
BATCH = 128
CHUNK = 100_000
DIM = 768
MEMORY = "30GB"
QUEUE = """
COPY (
    SELECT row_number() OVER (ORDER BY first DESC, year DESC NULLS LAST, corpusid) - 1 AS pos, corpusid
    FROM (
        SELECT p.corpusid, p.year,
            json_extract_string(p.externalids, '$.ArXiv') IS NOT NULL
            OR coalesce(list_contains(list_transform(p.fields, lambda f: f.category), 'Computer Science'), false)
            AS first
        FROM s.papers p
        SEMI JOIN (SELECT corpusid FROM s.abstracts WHERE abstract <> '') a USING (corpusid)
        ANTI JOIN have USING (corpusid)
    )
    ORDER BY pos
) TO '{out}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE {chunk})
"""


def log(msg: str) -> None:
    """Print a timestamped progress line."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def text_of(title: str | None, abstract: str | None, sep: str) -> str:
    """The model's input for a paper: title, separator, abstract."""
    return (title or "") + sep + (abstract or "")


def text_hash(text: str) -> int:
    """The first 8 bytes of the text's BLAKE2b hash, as an unsigned integer."""
    return int.from_bytes(hashlib.blake2b(text.encode(), digest_size=8).digest(), "little")


def queue(release: Path, vectors: Path) -> int:
    """Write the queue of papers to embed; return its length."""
    import duckdb  # noqa: PLC0415  # the snapshot extra, needed by this command only

    out = vectors / "ours" / release.name
    out.mkdir(parents=True, exist_ok=True)
    store = release / "store"
    con = duckdb.connect()
    con.execute(f"SET memory_limit='{MEMORY}'; SET temp_directory='{store / 'tmp'}'")
    con.execute(f"ATTACH '{store / 's2.duckdb'}' AS s (READ_ONLY)")
    con.execute("CREATE TABLE have (corpusid BIGINT)")
    shards = sorted((vectors / "s2" / release.name).glob("*.ids.npy"))
    if not shards:
        raise FileNotFoundError(f"no vectors under {vectors / 's2' / release.name}: run deeper_research/s2_vectors.py")
    for f in shards:
        con.execute("INSERT INTO have SELECT unnest(?)", [np.load(f).tolist()])
    have = con.execute("SELECT count(*) FROM have").fetchone()
    log(f"{have[0] if have else 0} vectors from Semantic Scholar")
    tmp = out / ".queue.parquet.tmp"
    # The query is this module's fixed text, the path one it built itself, never outside input.
    con.execute(QUEUE.format(out=tmp, chunk=CHUNK))  # noqa: S608
    tmp.rename(out / "queue.parquet")
    n = con.execute("SELECT count(*) FROM read_parquet(?)", [str(out / "queue.parquet")]).fetchone()
    return int(n[0]) if n else 0


def load_model() -> tuple[Any, Any]:
    """The tokenizer and the model with its proximity adapter active, on the GPU in float16."""
    from adapters import AutoAdapterModel  # noqa: PLC0415  # the embed extra, needed by this command only
    from transformers import AutoTokenizer  # noqa: PLC0415

    # transformers is not typed throughout, where installed; the hooks run without it.
    tok = AutoTokenizer.from_pretrained(BASE, revision=BASE_REVISION)  # type: ignore[no-untyped-call,unused-ignore]
    model = AutoAdapterModel.from_pretrained(BASE, revision=BASE_REVISION, attn_implementation="sdpa")
    model.load_adapter(ADAPTER, source="hf", load_as="proximity", set_active=True, revision=ADAPTER_REVISION)
    model.set_active_adapters("proximity")
    return tok, model.to("cuda").half().eval()


# The tokenizer and model are typed by optional libraries, absent where the linters run.
def embed_texts(tok: Any, model: Any, texts: list[str]) -> np.ndarray:  # noqa: ANN401
    """The CLS vectors of `texts`, float16, embedded in batches of the same token length, near enough, to save padding.

    The texts are tokenized once, and sorted by their number of tokens, not characters: on 4,096 papers of the queue,
    243 papers/s against 170, as characters per token vary from text to text.
    """
    import torch  # noqa: PLC0415  # the embed extra, needed by this command only

    ids = tok(texts, truncation=True, max_length=MAX_TOKENS, return_token_type_ids=False)["input_ids"]
    order = np.argsort([len(x) for x in ids], kind="stable")
    out = np.zeros((len(texts), DIM), np.float16)
    for i in range(0, len(texts), BATCH):
        idx = order[i : i + BATCH]
        enc = tok.pad({"input_ids": [ids[j] for j in idx]}, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            out[idx] = model(**enc).last_hidden_state[:, 0, :].cpu().numpy()
    return out


def embed(release: Path, vectors: Path, limit: int | None) -> None:
    """Embed the queue's chunks not yet done, at most `limit` of them."""
    import duckdb  # noqa: PLC0415  # the snapshot extra, needed by this command only

    out = vectors / "ours" / release.name
    q = out / "queue.parquet"
    con = duckdb.connect()
    row = con.execute("SELECT count(*) FROM read_parquet(?)", [str(q)]).fetchone()
    total = int(row[0]) if row else 0
    chunks = [k for k in range((total + CHUNK - 1) // CHUNK) if not (out / f"{k:04d}.npy").exists()]
    chunks = chunks[:limit] if limit is not None else chunks
    log(f"{total} papers in the queue; embedding {len(chunks)} chunks of {CHUNK}")
    tok, model = load_model()
    (out / "meta.json").write_text(
        json.dumps(
            {
                "model": BASE,
                "model_revision": BASE_REVISION,
                "adapter": ADAPTER,
                "adapter_revision": ADAPTER_REVISION,
                "input": "title [SEP] abstract",
                "max_tokens": MAX_TOKENS,
                "dtype": "float16",
                "versions": {p: version(p) for p in ("torch", "transformers", "adapters")},
                "release": release.name,
                "queue": total,
                "chunk": CHUNK,
            },
            indent=1,
        )
    )
    look = Lookup(release / "store")

    def fetch(k: int) -> tuple[list[int], list[str]]:
        """The corpusids of chunk k and their input texts, from the queue and the lookup files."""
        ids = [
            r[0]
            for r in con.cursor()
            .execute(
                "SELECT corpusid FROM read_parquet(?) WHERE pos >= ? AND pos < ? ORDER BY pos",
                [str(q), k * CHUNK, (k + 1) * CHUNK],
            )
            .fetchall()
        ]
        recs = look.papers(ids)
        missing = [c for c in ids if c not in recs]
        if missing:
            raise KeyError(f"chunk {k:04d}: {len(missing)} papers not in the lookup files, first {missing[:3]}")
        return ids, [text_of(recs[c].get("title"), recs[c].get("abstract"), tok.sep_token) for c in ids]

    with ThreadPoolExecutor(1) as pool:  # the next chunk's texts are read while the GPU embeds this one
        ahead = pool.submit(fetch, chunks[0]) if chunks else None
        for i, k in enumerate(chunks):
            t = time.time()
            ids, texts = ahead.result() if ahead else ([], [])
            ahead = pool.submit(fetch, chunks[i + 1]) if i + 1 < len(chunks) else None
            arrays = {
                f"{k:04d}.ids.npy": np.array(ids, dtype=np.int64),
                f"{k:04d}.hash.npy": np.array([text_hash(s) for s in texts], dtype=np.uint64),
                f"{k:04d}.npy": embed_texts(tok, model, texts),
            }
            for name, arr in arrays.items():  # the vectors last: their file marks the chunk done
                tmp = out / f".{name}.tmp"
                with tmp.open("wb") as f:
                    np.save(f, arr)
                tmp.rename(out / name)
            log(f"{k:04d}: {len(ids)} papers in {time.time() - t:.0f} s ({len(ids) / (time.time() - t):.0f}/s)")
    log("done")


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("queue", "embed"):
        p = sub.add_parser(name)
        p.add_argument("release", type=Path)
        p.add_argument("vectors", type=Path)
        if name == "embed":
            p.add_argument("--limit", type=int, default=None, help="stop after this many chunks")
    args = parser.parse_args(argv)
    if args.cmd == "queue":
        log(f"queue: {queue(args.release, args.vectors)} papers")
    else:
        embed(args.release, args.vectors, args.limit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
