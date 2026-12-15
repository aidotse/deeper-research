# Changelog

All notable changes to this project are documented in this file.

This file is managed by [Commitizen](https://commitizen-tools.github.io/commitizen/) and is updated automatically on
each `poe bump` (driven by [Conventional Commits](https://www.conventionalcommits.org/)). Do not edit it by hand.

## v0.5.1 (2026-12-15)

### Fix

- **gates**: a Coreset row without a paper link is reported, not a crash

## v0.5.0 (2026-12-14)

### Feat

- **check**: note two records of one work under different titles, for a merge
- **assign**: remove a paper the user took out, and merge a second record, in one step
- **gates**: check that every input seed is in the pool and, with a cluster, a coreset row
- **fulltext**: list a paper's tables and captions with show --tables

### Fix

- **assign**: a merge combines the two records' citations, through an alias pool.py applies
- **sheets**: list every frontier candidate on the naming sheet, first, with its rate
- **cluster**: a level reaches tau within one standard error, and is chosen again on every rerun
- **coverage**: a recency candidate enters the pool before the sheet
- **arxiv**: space arxiv.org requests 15 s apart across runs, with a time budget and resumable reruns
- **bib**: read arXiv abstract pages when the arXiv API fails
- **asta_config**: read the MCP file a session was started with
- **check**: check a verified row's evidence before G4
- **fulltext**: cut only the reference list from PDF text

## v0.4.0 (2026-11-30)

### Feat

- take Semantic Scholar answers from a local snapshot, the user's choice per pass
- **snapshot**: phrase search for the local API
- **snapshot**: a local stand-in for the Semantic Scholar API
- **snapshot**: nearest-neighbour index over a release's vectors
- **snapshot**: the table of which vector each paper holds in each release
- **snapshot**: our SPECTER2 vectors for papers Semantic Scholar has none for
- **snapshot**: convert Semantic Scholar's vectors to float16 shards
- **snapshot**: build the local store, its lookup files, and a live capture
- **snapshot**: downloader for Semantic Scholar bulk datasets

### Fix

- **snapshot**: refuse mixed export runs; build lookups in steps
- **snapshot**: record a file's size when its download starts

### Refactor

- move the local snapshot to its own repo

## v0.3.0 (2026-11-30)

### BREAKING CHANGE

- the scripts no longer run without S2_API_KEY.

### Feat

- **guard**: refuse what the spec forbids, by hooks that log every refusal
- **screen**: reconcile a sheet's verdicts after screening (E25), and fix the docs of E28-E30, E33
- **screen**: screen only from an abstract, by an agent with no lookups (E26)
- **assign**: refuse to reject a second record of a pool paper (E27)
- **screen**: match second records of a paper by title everywhere (E24)
- **net**: require the Semantic Scholar key

### Fix

- **guard**: dispatch only the pipeline's agents in a pass
- **check**: allow n/a in every dimension
- **check**: allow one anchor per cluster
- **screen**: count a stub abstract as none
- **cluster**: count holdout cutoffs from real publication dates
- **process**: restart a stopped Reconcile, and run recency queries through Asta
- **net**: wait out a busy service within one Bash call, and fail in one line
- **process**: stop orientation only once the Topic is covered, and mark a stopped dispatch in Tokens
- **gates**: refuse a conditional Reconciliation decision, and accept an unreported dispatch
- **collect**: treat a reference-list abstract as none, and account for every unrecorded no
- **collect**: screen abstract-less papers from their arXiv record or a labelled tldr

## v0.2.0 (2026-11-08)

### Feat

- **net**: send the Semantic Scholar key, and pace Graph API calls to its limit

## v0.1.0 (2026-10-30)

### BREAKING CHANGE

- `python3 tools/<mod>.py ...` is now
`uv run python -m deeper_research.<mod> ...`.

### Feat

- **docs**: publish every survey's map on the docs site
- scaffold the repo from the PyMaxQ template

### Fix

- delete local statusline
- **graph**: break ties in a community's cluster mix by cluster id
- **types**: reconcile the modules' annotations where they meet
- **expand**: import screen.Papers, which collect() uses since the WIP snapshot

### Refactor

- **cluster,match,recursive**: full type annotations and docstrings under strict lint
- **coverage,audit,fringe**: full type annotations and docstrings under strict lint
- **gates**: full type annotations and docstrings under strict lint
- **assign,expand,pool**: full type annotations and docstrings under strict lint
- **fulltext,bib,preflight,asta_config**: full type annotations and docstrings under strict lint
- **check,inputs,net,screen,graph,sheets**: full type annotations and docstrings under strict lint
- move tools/ into the deeper_research package
