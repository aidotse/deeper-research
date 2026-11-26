# Design: a local Semantic Scholar snapshot

A brief for a Claude Code session on the lab server, written 2026-11-25. It says what to build and why, what is already
measured, and what is still to decide. It is not spec: nothing here binds a pass until it is moved into the docs listed
in `CLAUDE.md`. Read `CLAUDE.md` and `README.md` first, for the project and its conventions.

## Setting up from scratch

For a machine with neither the repo nor its tools. The user does this, or the session with the user's go-ahead.

1. Install `git`, [uv](https://docs.astral.sh/uv/) and [Claude Code](https://code.claude.com/docs/en/overview), and log
    in to Claude Code.

2. Clone the repo and install its environment. The repo is private, so cloning needs a GitHub login with access to it,
    through `gh auth login` or an SSH key.

    ```bash
    git clone https://github.com/aidotse/deeper-research.git
    cd deeper-research
    git checkout feat/local
    uv sync
    uv run pre-commit install
    ```

3. Export `S2_API_KEY` in `~/.profile`, not `~/.bashrc`, so that non-interactive shells see it, then log in again.

4. Run `uv run python -m deeper_research.preflight`. Its `Graph API` line should read `ok (key)`. A 429 there is the
    throttling this brief works around, not a fault in the setup. Its `Asta key` line fails without an Asta key, and
    the command then exits 1: this work does not need Asta, so that failure can be ignored here.

5. Start Claude Code in the repo, and give it: "Read `design/s2-snapshot.md` and follow it."

## How to work

- Work on the branch `feat/local`. Commit with Conventional Commits, messages given through `git commit -F <file>`.
    Follow `CLAUDE.md`, "Git and commits" and "Code standards": `uv run poe lint` and `uv run poe test` pass before any
    PR.
- Bring the user the decisions that are theirs, one at a time, each with a recommendation: anything that changes what a
    pass does, its spec or its harness, and anything about the server's resources. Implementation choices inside those
    bounds are yours: state them and why.
- Mark any claim you could not check as `UNVERIFIED`. Several below are.
- Keep the user's email and other personal details out of every request to an outside service.
- The Semantic Scholar key is in `S2_API_KEY`, exported in `~/.profile`. The Datasets API needs it, and only a few
    calls.

## Why

The harness's scripts call the Semantic Scholar Graph API for the citation graph, metadata, phrase search, SPECTER2
embeddings and recommendations (table below). Since mid-November 2026 a valid key has met runs of HTTP 429 at near-zero
traffic, the cause outside the harness. A pass then halts (`H3`, `docs/process.md`, "When a pass ends"), and each halt
costs the user a decision and hours. The user has written to Semantic Scholar; a reply is expected by about 2026-12-01.

The user's decision, 2026-11-24: host Semantic Scholar's bulk datasets on the lab's servers, so that a pass runs either
on a named snapshot or on the live service, the user choosing per pass. The live service stays a path, for when its
throttling is fixed. Two side benefits: a pass on a fixed snapshot can be repeated exactly, and never meets a 429.

Related work, not part of this brief: running SPECTER2 locally (`docs/roadmap.md`, "Alternatives to Semantic Scholar"),
and a stress test of OpenAlex. Both stay on the roadmap.

## What the scripts take from Semantic Scholar

Every call goes through `deeper_research/net.py`, which retries, paces Semantic Scholar requests 1.1 s apart across
processes, and sends the key to `api.semanticscholar.org` alone. Papers are named `ARXIV:<id>`, `CorpusId:<n>`, or by
the 40-hex `paperId` that the API returns (`deeper_research/check.py`, `s2_ref`); `pool.json` keeps each paper's
`paperId` as `s2`.

| script | endpoint | fields or parameters |
| -- | -- | -- |
| `pool.py` | `POST graph/v1/paper/batch` | `externalIds,openAccessPdf,publicationDate,year,citationCount,referenceCount,references.paperId,embedding.specter_v2`; and `externalIds,openAccessPdf` |
| `expand.py` | `GET graph/v1/paper/{id}/references`, `.../citations` | `fields=paperId&limit=1000&offset=…`; a 400 past the offset limit is read as "capped" |
| `expand.py` | `GET graph/v1/paper/search/bulk` | `query="<phrase>"&fields=paperId&sort=citationCount:desc`; the first 50 kept |
| `expand.py` | `POST graph/v1/paper/batch` | `citationCount,referenceCount,references.paperId,citations.paperId`; `title,abstract,externalIds,openAccessPdf,tldr`; `abstract,tldr` |
| `fringe.py` | `POST graph/v1/paper/batch` | `title,abstract,tldr,externalIds,publicationDate,year,citationCount,referenceCount,references.paperId,embedding.specter_v2` |
| `fringe.py` | `POST recommendations/v1/papers` | `positivePaperIds`, `fields=paperId,externalIds`, `limit` up to 500 |
| `assign.py` | `POST graph/v1/paper/batch` | `title,externalIds,openAccessPdf`, with `embedding.specter_v2` for `add` |
| `bib.py` | `POST graph/v1/paper/batch` | `title,authors,year,venue,publicationDate,externalIds` |
| `graph.py` | `POST graph/v1/paper/batch` | `title,year,citationCount,references.externalIds` |
| `fulltext.py` | `POST graph/v1/paper/batch` | `openAccessPdf` |
| `preflight.py` | `POST graph/v1/paper/batch` | `title`, as a health check |

The batch endpoint takes up to 500 IDs and answers in input order, with `null` for an ID it does not know. Check the
call sites themselves before relying on this table: it was written from a grep.

Asta, which the agents call, runs on the same corpus ("an MCP extension of our Semantic Scholar API", Ai2). It is out of
scope here: agents read through it, and its calls have mostly succeeded in the audit's runs.

## The datasets

Measured on 2026-11-24 from release `2026-11-17`, through the Datasets API
(`https://api.semanticscholar.org/datasets/v1`):

| dataset | records | compressed | what it serves |
| -- | -- | -- | -- |
| `papers` | 200M | 53.6 GB | title, authors, year, venue, publication date, external IDs, citation and reference counts |
| `abstracts` | 100M | 30.5 GB | abstracts, and open-access information (URL, status, licence) |
| `tldrs` | 58M | about 6 GB, from the README; not measured | `tldr` |
| `paper-ids` | 450M | about 15 GB, from the README; not measured | the 40-hex `paperId` to `corpusid`, with a `primary` flag |
| `citations` | 2.4B | 406.9 GB | citing and cited `corpusid`, with contexts and intents; the cited side can be null |
| `embeddings-specter_v2` | 120M | 597.5 GB | SPECTER2 vectors, as JSON strings of floats |

- Releases come weekly: 206 since 2022-05-10. The Datasets API also serves diffs between releases
    (`/diffs/{from}/to/{to}/{dataset}`, update and delete files); their sizes were not measured.
- Every file is gzipped JSON lines, keyed by `corpusid`. Public samples of each are at
    `https://s3-us-west-2.amazonaws.com/ai2-s2ag/samples/MANIFEST.txt`, with Ai2's `s2ag.py` loader. Start from those.
- The download links are presigned S3 URLs on `ai2-s2ag.s3.amazonaws.com`, valid about a week. Never print or log them:
    they carry credentials.
- From the user's laptop, one connection read about 3 MB/s and eight read about 7 MB/s. The server's link will differ:
    measure it first, with ranged reads of one shard.
- Licences: the data is ODC-BY, the embeddings Apache 2.0. Both allow hosting within the lab, with attribution. Check
    each dataset's README for its own terms.

Most of the bulk is fields the scripts never read. The citation contexts dominate `citations`. Stripped to two integer
IDs, 2.4B edges are about 19 GB uncompressed. The embeddings are about 370 GB as `float32`, and half that as `float16`.
These are estimates, `UNVERIFIED` until measured.

## What to build

1. `A downloader`. It lists releases, downloads chosen datasets of one release, and later applies diffs. It resumes
    after an interruption, checks each file's size, and refreshes expired links through the Datasets API. It can stream
    each shard straight into the build step, so the raw files need not all sit on disk at once.
2. `A build step`. It reduces each dataset to the fields the table above needs, into a store that answers the calls
    below fast. Records the release ID with the data. Needed:
    - lookup by `paperId`, `CorpusId:<n>` and `ARXIV:<id>`, through `paper-ids` and `externalIds`;
    - a paper's references and citations, both directions;
    - phrase search over titles and abstracts, sorted by citation count;
    - vectors by paper, and nearest neighbours over them, for recommendations.
3. `A local service` answering the endpoints in the table, with the same request and response shapes, so that the
    scripts change only their base URL. Read the API's documentation for the exact shapes, and check them against real
    responses before relying on them.
4. `The switch in the harness`. `net.py` takes the base URL from configuration. The pacing and the key apply to the live
    service only. The retrieval log records which source a pass used, and for a snapshot its release ID, so that a
    reader knows what the pass saw. This step changes the spec (`docs/external_services.md`, `docs/tooling.md`,
    `docs/formats.md`); bring the wording to the user.

Tests: the repo's pytest suite, on fixtures built from the public samples. A check that the local service and the live
API answer a fixed set of calls the same way, run once the service is up and the live API is answering, would show where
they differ.

## Decisions for the user

Bring each with a recommendation; the first two before downloading anything large.

- `Which datasets`. All six, or skip `embeddings-specter_v2` (597.5 GB) and compute SPECTER2 locally instead. Without
    the dataset, recommendations need vectors for a candidate universe the harness computes itself, and the pool's
    vectors differ from the live service's (`UNVERIFIED` by how much).
- `Server resources`. Disk for the raw shards, or none if streamed; disk for the built store; memory and cores for the
    build and for nearest-neighbour search. Measure first, then propose.
- `Where passes run, and how they reach the service`. On the server, or on a laptop reaching it over the network.
- `How the snapshot is kept current`. Weekly diffs, or a fresh release when a pass needs one. The recency queries
    (`docs/process.md`, step 1) run live through Asta, so a snapshot's lag of some weeks may be acceptable; the user
    decides.
- `Faithful or better`. The live API caps some answers: references and citations past an offset limit, and search
    results. A local service could lift the caps, which helps coverage but makes a pass on a snapshot differ from one on
    the live service in more than its data.
- `Recommendations`. The live endpoint's method is not public. Whether its default draws only from recent papers is
    `UNVERIFIED`. A local stand-in, nearest neighbours to the seeds' mean vector for instance, is a different route, and
    the fringe route's spec would say so.

## Done when

- A pass's scripts run end to end against the local service with no call to `api.semanticscholar.org`, and the repo's
    checks pass.
- A pass can be pointed at the snapshot or the live service by configuration, and its retrieval log says which.
- The docs say how to build, update and serve a snapshot, and the roadmap item is updated.
