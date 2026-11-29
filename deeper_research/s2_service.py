"""A local stand-in for the Semantic Scholar API, answering from one release of the local store.

Usage:
    uv run --extra snapshot --extra embed python -m deeper_research.s2_service serve RELEASE_DIR VECTORS_DIR [--port N]

It listens on 127.0.0.1 only, and answers the calls the scripts make, in the live API's form (recorded by
deeper_research/s2_capture.py), under the same paths:

    POST /graph/v1/paper/batch?fields=...                 records of up to 500 papers, null for an unknown one
    GET  /graph/v1/paper/{id}/references?fields=paperId   a paper's references, by `offset` and `limit` (at most 1000)
    GET  /graph/v1/paper/{id}/citations?fields=paperId    the papers citing it, likewise
    GET  /graph/v1/paper/search/bulk?query=...&sort=...   papers matching a phrase, 1000 a page, with a `token`
    POST /recommendations/v1/papers?fields=...&limit=N    recent papers like the positive seeds (see below)

A paper is named as `CorpusId:<n>`, `ARXIV:<id>` or its 40-hex paperId. Every answer carries the header
`X-S2-Release`, naming the release it came from. The live API's caps are kept: `offset + limit` under 10,000, else 400;
the citation lists of a batch share 9,999 entries. Its form is kept too: keys in its order, nulls where it gives
nulls, and `title`, `authors` and `openAccessPdf` added unasked when `abstract`, `tldr`, or a reference or citation
list is asked for, as it does.

How the answers differ from the live API's, so that a reader knows what to expect (docs/roadmap.md):

- `Recommendations` — a transparent stand-in, not Semantic Scholar's recommender, whose method is not published. The
  seeds' unit vectors are averaged, and the papers of the RECENT_DAYS before the release (by publication date; an
  undated paper counts as recent when its corpusid is at least that of the 5th percentile of the dated recent ones,
  as corpusids grow with time) are ranked by cosine similarity to it, exactly. The live endpoint answers from about the
  60 days before the call, measured on 2026-11-27; its list and ours differ.
- `The release's age` — the answers are those of the release, not today's: papers, citations and counts added since
  are missing, until the store is updated.
- `Reference lists elided by publishers` — the live API answers null for the reference lists of some papers, by
  publishers' terms the datasets do not record. A paper's references are given as null here when the store has no
  open-access disclaimer for it, the rule that matched the live API for 90 of 91 papers sampled on 2026-11-27
  (`UNVERIFIED` beyond them). `--all-references` serves every list the store holds instead.
- `The batch's shared citation budget` — the live API gave one batch's 9,999 citation entries all to the most-cited
  paper and none to the others (one call observed). Here they go to the papers in descending order of citation
  count, each taking what is left, up to all of its own. A script that pages a short list from its own endpoint, as
  deeper_research/expand.py does, gets the same papers either way.
- `Order within lists` — references and citations come in order of corpusid; the live order is its own.
- `Vectors` — float16 values, where the live API gives float32 (they differ by up to 0.008, which leaves cosine
  similarities as they are); for a paper whose vector Semantic Scholar's dump lacks, ours, from title and abstract
  (deeper_research/s2_embed.py); none for a paper with neither, as the live API may have one.
- `openAccessPdf` — the store's, with its disclaimer when the store has one; the live API writes its disclaimer anew
  for each call, naming the fields it elided. Only its `url` is read by the scripts.
- `Search` — a stemmed phrase match in titles and abstracts, ordered by citation count (deeper_research/s2_search.py).
  The live API also searches the abstracts Semantic Scholar holds but does not redistribute, about half of all
  abstracts, so totals run lower here and its top papers can be missing; its token is its own. Only `query`, `fields`,
  `sort` (by `citationCount`, else by corpusid) and `token` are served; other filters are refused with a 400.
- `IDs` — only the three forms above; `DOI:` and the others the live API accepts are answered as unknown.
"""

import argparse
import json
import re
import sys
import threading
import time
import urllib.parse
from collections.abc import Callable
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import numpy as np

from deeper_research.s2_lookup import Lookup
from deeper_research.s2_search import Search
from deeper_research.s2_versions import Versions

PORT = 8282
MAX_BATCH = 500
MAX_PAGE = 1000
DEFAULT_PAGE = 100
OFFSET_CAP = 10_000
CITATION_BUDGET = 9_999
RECENT_DAYS = 60
MAX_RECOMMENDATIONS = 500
SEARCH_PARAMS = {"query", "fields", "sort", "token"}
SHA = re.compile(r"[0-9a-f]{40}")
# The live API's order of a record's keys, as captured.
ORDER = [
    "paperId",
    "externalIds",
    "title",
    "venue",
    "year",
    "referenceCount",
    "citationCount",
    "openAccessPdf",
    "tldr",
    "publicationDate",
    "embedding",
    "authors",
    "abstract",
    "citations",
    "references",
]
ADDED = ("title", "authors", "openAccessPdf")
TRIGGERS = {"abstract", "tldr", "references", "citations"}
SCALAR = {"externalIds", "title", "venue", "year", "referenceCount", "citationCount", "openAccessPdf", "tldr"}
SCALAR |= {"publicationDate", "embedding", "authors", "abstract"}
LISTED = {"paperId", "externalIds"}  # what the scripts ask of a list's entries


class ApiError(Exception):
    """An answer other than 200, in the live API's form: {"error": message}."""

    def __init__(self, status: int, message: str) -> None:
        """Keep the status and message."""
        super().__init__(message)
        self.status = status


def log(msg: str) -> None:
    """Print a timestamped progress line."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def parse_fields(spec: str) -> tuple[list[str], dict[str, set[str]]]:
    """A `fields` parameter as (the record's own fields, {list: the fields of its entries})."""
    own: list[str] = []
    nested: dict[str, set[str]] = {}
    for f in filter(None, (x.strip() for x in spec.split(","))):
        top, _, sub = f.partition(".")
        if top in ("references", "citations"):
            nested.setdefault(top, set()).add(sub or "paperId")
        elif top == "embedding":
            own.append("embedding")
        elif top in SCALAR or top == "paperId":
            own.append(top)
        else:
            raise ApiError(400, f"Unrecognized or unsupported fields: [{top}]")
    return own, nested


def external_ids(rec: dict[str, Any], cid: int) -> dict[str, Any]:
    """A record's externalIds as the live API gives them: nulls left out, the corpusid last, as an integer."""
    return {k: v for k, v in (rec.get("externalIds") or {}).items() if v is not None} | {"CorpusId": cid}


def open_access(rec: dict[str, Any]) -> dict[str, Any]:
    """The record's openAccessPdf: the store's, or the empty form the live API gives a paper with none."""
    oa = rec.get("oa") or {}
    out = {"url": oa.get("url") or "", "status": oa.get("status"), "license": oa.get("license")}
    if oa.get("disclaimer"):
        out["disclaimer"] = oa["disclaimer"]
    return out


class Snapshot:
    """One release of the local store, read for the service: lookups, citation graph, vectors."""

    def __init__(self, release_dir: Path, vectors: Path, *, all_references: bool = False) -> None:
        """Open the release's lookup files, store and vectors."""
        import duckdb  # noqa: PLC0415  # the snapshot extra, needed by the service only

        self.release = release_dir.name
        self.look = Lookup(release_dir / "store")
        self.db = duckdb.connect(str(release_dir / "store" / "s2.duckdb"), read_only=True)
        self.local = threading.local()
        self.versions = Versions(vectors)
        self.all_references = all_references
        self.recent_ids, self.recent = self.recent_vectors()
        built = (release_dir / "store" / "search" / "meta.json").exists()
        self.phrases = Search(release_dir / "store") if built else None

    def cursor(self) -> Any:  # noqa: ANN401  # a DuckDB cursor; duckdb is an optional dependency
        """This thread's cursor on the store, as a DuckDB connection is not shared across threads."""
        if not hasattr(self.local, "cur"):
            self.local.cur = self.db.cursor()
        return self.local.cur

    # --- naming papers

    def resolve(self, ids: list[str]) -> list[int | None]:
        """The corpusid of each paper named, or None for one not known or not named in a form served."""
        arxiv = [i[6:] for i in ids if i.upper().startswith("ARXIV:")]
        shas = [i.lower() for i in ids if SHA.fullmatch(i.lower())]
        by_arxiv = self.look.by_arxiv(arxiv) if arxiv else {}
        by_sha = self.look.by_sha(shas) if shas else {}
        out: list[int | None] = []
        for i in ids:
            if i.startswith("CorpusId:") and i[9:].isdigit():
                out.append(int(i[9:]))
            elif i.upper().startswith("ARXIV:"):
                out.append(by_arxiv.get(i[6:]))
            elif SHA.fullmatch(i.lower()) and i.lower() in by_sha:
                out.append(by_sha[i.lower()][0])
            else:
                out.append(None)
        return out

    def one(self, pid: str) -> tuple[int, dict[str, Any]]:
        """The corpusid and record of one paper named in a path, or a 404 as the live API gives."""
        cid = self.resolve([pid])[0]
        rec = self.look.papers([cid]).get(cid) if cid is not None else None
        if cid is None or rec is None:
            raise ApiError(404, f"Paper with id {pid} not found")
        return cid, rec

    # --- the citation graph

    def edges(self, table: str, key: str, other: str, cids: list[int]) -> dict[int, list[int | None]]:
        """{paper: its references or citers, by corpusid in order, None for an unresolved reference}."""
        if not cids:
            return {}
        # The table and column names are this module's fixed text; the corpusids are parameters.
        sql = f"SELECT {key}, {other} FROM {table} WHERE {key} IN (SELECT unnest(?)) ORDER BY {key}, {other} NULLS LAST"  # noqa: S608
        out: dict[int, list[int | None]] = {c: [] for c in cids}
        for k, o in self.cursor().execute(sql, [cids]).fetchall():
            out[k].append(o)
        return out

    def elided(self, rec: dict[str, Any]) -> bool:
        """Whether the live API would give this paper's references as null (see the module's docstring)."""
        return not self.all_references and not (rec.get("oa") or {}).get("disclaimer")

    def entries(self, cids: list[int | None], fields: set[str]) -> list[dict[str, Any]]:
        """List entries for papers by corpusid, with the fields asked: paperId, externalIds."""
        recs = self.look.papers([c for c in cids if c is not None])
        out = []
        for c in cids:
            rec = recs.get(c) if c is not None else None
            e: dict[str, Any] = {"paperId": rec.get("paperId") if rec else None}
            if "externalIds" in fields:
                e["externalIds"] = external_ids(rec, c) if rec and c is not None else None
            out.append(e)
        return out

    # --- the endpoints

    def batch(self, fields: str, ids: list[str]) -> list[dict[str, Any] | None]:
        """POST /graph/v1/paper/batch."""
        if len(ids) > MAX_BATCH:
            raise ApiError(400, f"-- Too many ids. {MAX_BATCH} maximum.")
        return self.records(fields, ids)

    def records(self, fields: str, ids: list[str]) -> list[dict[str, Any] | None]:
        """Records of the papers named, with the fields asked, in the live API's form; null for an unknown paper."""
        own, nested = parse_fields(fields)
        asked = set(own) | set(nested)
        if asked & TRIGGERS:
            asked |= set(ADDED)
        cids = self.resolve(ids)
        recs = self.look.papers([c for c in cids if c is not None])
        found = [c for c in cids if c is not None and c in recs]
        vecs = self.versions.vectors(found, self.release) if "embedding" in asked else {}
        refs = self.edges("refs", "citing", "cited", found) if "references" in nested else {}
        cites = self.citation_budget(found, recs) if "citations" in nested else {}
        out: list[dict[str, Any] | None] = []
        for c in cids:
            rec = recs.get(c) if c is not None else None
            if c is None or rec is None:
                out.append(None)
                continue
            ctx = {"vecs": vecs, "refs": refs, "cites": cites, "nested": nested}
            out.append({k: self.value(k, c, rec, ctx) for k in ORDER if k == "paperId" or k in asked})
        return out

    def value(self, key: str, c: int, rec: dict[str, Any], ctx: dict[str, Any]) -> Any:  # noqa: ANN401  # any JSON value
        """The value of one field of a batch record, in the live API's form."""
        simple: dict[str, Callable[[], Any]] = {
            "paperId": lambda: rec.get("paperId"),
            "externalIds": lambda: external_ids(rec, c),
            "openAccessPdf": lambda: open_access(rec),
            "authors": lambda: [
                {"authorId": a.get("authorId"), "name": a.get("name")} for a in rec.get("authors") or []
            ],
            "tldr": lambda: (
                {"model": rec["tldr"].get("model"), "text": rec["tldr"].get("text")} if rec.get("tldr") else None
            ),
            "venue": lambda: rec.get("venue", ""),
            "references": lambda: (
                None if self.elided(rec) else self.entries(ctx["refs"][c], ctx["nested"]["references"])
            ),
            "citations": lambda: self.entries(ctx["cites"][c], ctx["nested"]["citations"]),
        }
        if key == "embedding":
            v = ctx["vecs"].get(c)
            return {"model": "specter_v2", "vector": v.astype(float).tolist()} if v is not None else None
        return simple[key]() if key in simple else rec.get(key)

    def citation_budget(self, cids: list[int], recs: dict[int, dict[str, Any]]) -> dict[int, list[int | None]]:
        """Each paper's citers within the batch's shared budget, the most-cited papers served first."""
        out: dict[int, list[int | None]] = {c: [] for c in cids}
        left = CITATION_BUDGET
        for c in sorted(set(cids), key=lambda c: (-(recs[c].get("citationCount") or 0), c)):
            if left <= 0:
                break
            # A paper's citers, by corpusid; the budget caps how many are fetched.
            rows = self.cursor().execute("SELECT citing FROM cites WHERE cited = ? ORDER BY citing LIMIT ?", [c, left])
            out[c] = [r[0] for r in rows.fetchall()]
            left -= len(out[c])
        return out

    def page(self, pid: str, endpoint: str, query: dict[str, str]) -> dict[str, Any]:
        """GET /graph/v1/paper/{id}/references or /citations."""
        offset, limit = int(query.get("offset", 0)), int(query.get("limit", DEFAULT_PAGE))
        if limit > MAX_PAGE:
            raise ApiError(400, f"limit must be <= {MAX_PAGE}")
        if offset + limit >= OFFSET_CAP:
            raise ApiError(400, f"offset + limit must be < {OFFSET_CAP}")
        fields = parse_fields(query.get("fields", "paperId"))[0] or ["paperId"]
        cid, rec = self.one(pid)
        out: dict[str, Any] = {}
        if endpoint == "references":
            authors = [{"authorId": a.get("authorId"), "name": a.get("name")} for a in rec.get("authors") or []]
            info = {"openAccessPdf": open_access(rec), "title": rec.get("title"), "authors": authors}
            if self.elided(rec):
                return {"data": None, "citingPaperInfo": info}
            # The citing paper's references, by corpusid; LIMIT and OFFSET are parameters.
            sql = "SELECT cited FROM refs WHERE citing = ? ORDER BY cited NULLS LAST LIMIT ? OFFSET ?"
            key, wrap = "citedPaper", info
        else:
            sql = "SELECT citing FROM cites WHERE cited = ? ORDER BY citing LIMIT ? OFFSET ?"
            key, wrap = "citingPaper", None
        rows = [r[0] for r in self.cursor().execute(sql, [cid, limit + 1, offset]).fetchall()]
        out["offset"] = offset
        if len(rows) > limit:
            out["next"] = offset + limit
        if wrap is not None:
            out["citingPaperInfo"] = wrap
        out["data"] = [{key: e} for e in self.entries(rows[:limit], set(fields))]
        return out

    def search(self, query: dict[str, str]) -> dict[str, Any]:
        """GET /graph/v1/paper/search/bulk."""
        if self.phrases is None:
            raise ApiError(
                404, "search/bulk: the phrase index of this release is not built (deeper_research/s2_search.py)"
            )
        extra = set(query) - SEARCH_PARAMS
        if extra:
            raise ApiError(400, f"search/bulk: parameters not served by the local snapshot: {', '.join(sorted(extra))}")
        total, page, token = self.phrases.search(query.get("query", ""), query.get("sort"), query.get("token"))
        own = [f for f in parse_fields(query.get("fields", "paperId"))[0] if f != "paperId"]
        recs = self.records(",".join(own) or "paperId", [f"CorpusId:{c}" for c in page])
        return {"total": total, "token": token, "data": [r for r in recs if r is not None]}

    # --- recommendations

    def recent_vectors(self) -> tuple[np.ndarray, np.ndarray]:
        """The corpusids and unit vectors of the release's recent papers, for the recommendations stand-in."""
        end = date.fromisoformat(self.release)
        start = (end - timedelta(days=RECENT_DAYS)).isoformat()
        cur = self.cursor()
        dated = cur.execute(
            "SELECT corpusid FROM papers WHERE publicationdate >= ? AND publicationdate <= ?", [start, end.isoformat()]
        ).fetchnumpy()["corpusid"]
        floor = int(np.percentile(dated, 5)) if len(dated) else 2**62
        undated = cur.execute(
            "SELECT corpusid FROM papers WHERE publicationdate IS NULL AND corpusid >= ?", [floor]
        ).fetchnumpy()["corpusid"]
        ids = np.unique(np.concatenate([np.asarray(dated), np.asarray(undated)])).astype(np.int64).tolist()
        vecs = self.versions.vectors(ids, self.release)
        keep = np.array(sorted(vecs), dtype=np.int64)
        mat = np.stack([vecs[int(c)] for c in keep]).astype(np.float32) if len(keep) else np.zeros((0, 768), np.float32)
        mat /= np.linalg.norm(mat, axis=1, keepdims=True)
        log(f"recommendations: {len(keep)} recent papers with a vector ({len(dated)} dated, {len(undated)} undated)")
        return keep, mat.astype(np.float16)

    def recommend(self, fields: str, limit: int, positives: list[str]) -> dict[str, Any]:
        """POST /recommendations/v1/papers: recent papers nearest the mean of the seeds' vectors."""
        limit = min(limit, MAX_RECOMMENDATIONS)
        seeds = [c for c in self.resolve(positives) if c is not None]
        vecs = self.versions.vectors(seeds, self.release)
        if not vecs:
            return {"recommendedPapers": []}
        q = np.stack([v.astype(np.float32) / np.linalg.norm(v.astype(np.float32)) for v in vecs.values()]).mean(0)
        sims = self.recent.astype(np.float32) @ (q / np.linalg.norm(q))
        order = np.argsort(-sims)
        chosen = [int(self.recent_ids[i]) for i in order[: limit + len(seeds)] if int(self.recent_ids[i]) not in vecs]
        own = parse_fields(fields)[0] or ["paperId"]
        recs = self.records(
            ",".join(f for f in own if f != "paperId") or "paperId", [f"CorpusId:{c}" for c in chosen[:limit]]
        )
        return {"recommendedPapers": [r for r in recs if r is not None]}


def dispatch(snap: Snapshot, method: str, path: str, query: dict[str, str], body: dict[str, Any]) -> Any:  # noqa: ANN401
    """The answer to one request, or ApiError."""
    if method == "POST" and path == "/graph/v1/paper/batch":
        return snap.batch(query.get("fields", ""), body.get("ids") or [])
    if method == "POST" and path == "/recommendations/v1/papers":
        limit = int(query.get("limit", DEFAULT_PAGE))
        return snap.recommend(query.get("fields", ""), limit, body.get("positivePaperIds") or [])
    if method == "GET" and path == "/graph/v1/paper/search/bulk":
        return snap.search(query)
    if method == "GET" and (m := re.fullmatch(r"/graph/v1/paper/([^/]+)/(references|citations)", path)):
        return snap.page(m.group(1), m.group(2), query)
    raise ApiError(404, f"Not served by the local snapshot: {method} {path}")


def handler(snap: Snapshot) -> type[BaseHTTPRequestHandler]:
    """The request handler, bound to one snapshot."""

    class Handler(BaseHTTPRequestHandler):
        """Routes the live API's paths to the snapshot."""

        def answer(self, status: int, body: Any) -> None:  # noqa: ANN401  # any JSON value
            """Send a JSON answer, with the release it came from."""
            data = json.dumps(body, separators=(",", ":")).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-S2-Release", snap.release)
            self.end_headers()
            self.wfile.write(data)

        def route(self, method: str) -> None:
            """Answer one request, or the live API's error for it."""
            url = urllib.parse.urlparse(self.path)
            query = {k: v[-1] for k, v in urllib.parse.parse_qs(url.query).items()}
            path = urllib.parse.unquote(url.path)
            try:
                body: dict[str, Any] = {}
                if method == "POST":
                    body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                self.answer(200, dispatch(snap, method, path, query, body))
            except ApiError as e:
                self.answer(e.status, {"error": str(e)})
            except (ValueError, KeyError) as e:
                self.answer(400, {"error": f"{type(e).__name__}: {e}"})

        def do_GET(self) -> None:  # noqa: N802  # the name http.server calls
            """Answer a GET."""
            self.route("GET")

        def do_POST(self) -> None:  # noqa: N802  # the name http.server calls
            """Answer a POST."""
            self.route("POST")

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002, ANN401  # http.server's signature
            """Log each request with a timestamp, to standard output."""
            log(f"{self.command} {self.path} {args[1] if len(args) > 1 else ''}")

    return Handler


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("release_dir", type=Path)
    s.add_argument("vectors", type=Path)
    s.add_argument("--port", type=int, default=PORT)
    s.add_argument("--all-references", action="store_true", help="serve reference lists the live API elides")
    args = parser.parse_args(argv)
    snap = Snapshot(args.release_dir, args.vectors, all_references=args.all_references)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler(snap))
    log(f"serving release {snap.release} on http://127.0.0.1:{args.port}")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
