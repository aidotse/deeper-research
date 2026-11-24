# How this harness differs from Asta's agents

For information only, not instructions.

Asta is the Allen Institute for AI's (Ai2) ecosystem for AI in science, announced in August 2025. It has three parts:

- `Agents` — a research assistant that finds papers (built on Ai2 Paper Finder), summarizes a literature (built on Ai2
    Scholar QA), and, in beta, analyzes data.
- `AstaBench` — an open benchmark for scientific agents, whose literature tasks Ai2 reports as the most mature.
- `Resources` — tools and baseline agents for developers. Among them is the Scientific Corpus Tool, an MCP server that
    Ai2 describes as "an MCP extension of our Semantic Scholar API" over an index of more than 200M papers.

This harness uses only that last tool: it is the MCP server the agents here call as `mcp__asta__<tool>`
(`docs/external_services.md`, "Asta"). This page compares the harness with Asta's agents, mainly Scholar QA and Paper
Finder, which do work much like its own.

The short answer: Scholar QA answers a question from the passages that rank highest for it, in one run, while this
harness builds a verified, reusable map of a literature and answers questions from that map. Asta is a closer comparison
than Deep Research (`docs/vs_deep_research.md`). It searches the same scholarly index, puts evidence first, and is open
source.

A caveat first. Asta is known here only from Ai2's public descriptions: the announcement of 2025-08-26, the Scholar QA
blog post and its update of March 2025, and the AstaBench paper. Ai2 says the open-source agents may differ from the
production ones, and both change. Read the comparison as Ai2 describes the agents, not as a specification of either.

## What the agents do

- `Scholar QA` ("Summarize literature") takes a research question and returns a report that answers it.
    - It retrieves passages from open-access full texts and abstracts, scored by a mix of keyword (BM25) and embedding
        search. A reranker keeps the top 50 passages.
    - An LLM then extracts quotes from them, drafts an outline, assigns the quotes to sections, and writes the report one
        section at a time.
    - Each section opens with a one-line summary, and each citation shows the excerpts behind it.
    - List-like sections get a comparison table, whose cells are generated from the papers' full text.
- `Paper Finder` ("Find papers") takes a description of the papers wanted and returns a list. It reformulates queries,
    follows citations, and explains why each paper is relevant.

## Where the approaches differ

- `What the product is` — Scholar QA produces a report per question, and Paper Finder a list per query. The next
    question starts over. This harness produces a persistent survey: a pool of papers, computed clusters, verified
    coreset rows and a retrieval log. Outputs are views over the survey and can be regenerated. A later pass extends the
    survey rather than redoing it. See `docs/formats.md`.
- `How papers are chosen` — both agents follow relevance to the query. Scholar QA keeps the 50 passages that rank
    highest, so a paper is in the report if a passage of it ranks well. This harness selects for coverage. It gathers a
    pool of hundreds of papers, computes clusters, and fills each in roles. Dissenting and overlooked (`fringe`) papers
    are searched for deliberately, because ranking does not surface them. See `docs/coresets.md`.
- `How the material is organized` — Scholar QA's sections come from an outline its LLM drafts in each run. Here the
    clusters are computed from embeddings and shared references, with stability figures that chose their parameters, so
    the same pool gives the same clusters. See `docs/process.md`, step 3.
- `What counts as verified` — Scholar QA is evidence-first. It extracts quotes before it writes, and shows them with
    each citation, so a reader can check a claim against its source. Ai2 describes no separate step that checks each
    claim against its quote after writing. Here every coreset row is checked against the paper's body text, with quotes
    recorded. Each claim records whether it came from the abstract, a snippet or the full text, and anything unchecked
    is marked `[abstract-only]` in the output. See `docs/verification.md`.
- `When it stops` — Scholar QA works within a fixed budget of passages. How Paper Finder decides it has found enough is
    not described. This harness stops on a measured test: when sampled papers left out of the coreset no longer change
    the output. See `docs/process.md`, step 7.
- `What it refuses to claim` — this harness never claims that something does not exist without a targeted probe, and
    never reads field statistics off the coreset, because the coreset is selected for coverage, not in proportion to the
    literature. Ai2 states no such rules for Scholar QA. Among its stated limitations, it tends to fit all the evidence
    it retrieved into the answer, even when loosely related.
- `Reproducibility` — for evaluation, Asta's tools can restrict retrieval to papers published before a fixed date, so
    that a benchmark task gives stable results. A user's run is live, and its report is written anew each time. Here a
    pass records every query, the clustering parameters, every correction and every user override, and the clustering
    runs on pinned library versions. A result can be traced and rerun.
- `Who steers` — Asta's agents run from a query. Here the user steers through the input, and reviews the computed
    clusters in an interactive viewer: before the expensive stage if they ask for it, or if the clustering signals a
    misread topic, and otherwise with the output.

## Where Asta is the better tool

It is far faster and cheaper: a report in minutes, against an estimated one to one and a half million tokens and several
hours for a pass here. Its retrieval searches the full text of millions of open-access papers directly. Its agents are
benchmarked in the open, on AstaBench. For a question about a field that needs a cited answer now, or a topic you will
not return to, it is the right choice.

## Using both

The harness already relies on Asta: its agents reach Semantic Scholar through Asta's corpus tool, for searches,
abstracts and full-text snippets (`docs/external_services.md`).

A Scholar QA report or a Paper Finder list fits this harness's first step, orientation, in the same way as a Deep
Research report. It can be listed as an item in an input's `Context`. The papers it names then enter the pool, and
nothing from it is cited until the paper behind it has been verified.

This harness earns its cost when three things hold:

- the topic will be revisited over months;
- the claims have to be publication grade;
- the goal is to find under-explored directions, not to summarise the consensus.

## Sources

- Ai2, [Asta: Accelerating science through trustworthy agentic AI](https://allenai.org/blog/asta), 2025-08-26.
- Ai2, [Introducing Ai2 ScholarQA](https://allenai.org/blog/ai2-scholarqa), with its March 2025 update.
- [AstaBench: Rigorous Benchmarking of AI Agents with a Scientific Research Suite](https://arxiv.org/abs/2510.21652),
    arXiv 2510.21652, ICLR 2026.
