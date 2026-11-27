"""The lookup files of the local store, `deeper_research/s2_lookup.py`: records kept faithfully, and found by any ID."""

import json
from pathlib import Path
from typing import Any

from deeper_research import s2_lookup as lk

RECORD: dict[str, Any] = {
    "paperId": "ab" * 20,
    "title": "A paper",
    "venue": "",
    "authors": [],
    "year": None,
    "externalIds": {"ArXiv": "2106.15928", "DOI": None, "CorpusId": "42"},
    "tldr": None,
    "oa": {"url": "", "status": None},
}


def test_pack_drops_nulls_and_corpusid_keeps_empties() -> None:
    """A record loses its null values and its own corpusid, and keeps empty strings and lists, which the API shows."""
    out = lk.unpack(lk.pack(json.dumps(RECORD)))
    assert out == {
        "paperId": "ab" * 20,
        "title": "A paper",
        "venue": "",
        "authors": [],
        "externalIds": {"ArXiv": "2106.15928"},
        "oa": {"url": ""},
    }


def make_store(root: Path) -> Path:
    """A store with two paper shards, one paperId file per hex digit, and the arXiv file, holding two papers."""
    folder = root / "lookup"
    folder.mkdir()
    shards: list[tuple[str, int, int]] = [("papers-00.sqlite", 0, 99), ("papers-01.sqlite", 100, 2**62)]
    (folder / "meta.json").write_text(json.dumps({"papers": shards}))
    for name, lo, _ in shards:
        db = lk.new_db(folder / name, "CREATE TABLE paper (corpusid INTEGER PRIMARY KEY, rec BLOB NOT NULL);")
        cid = 42 if lo == 0 else 4200
        db.execute("INSERT INTO paper VALUES (?, ?)", [cid, lk.pack(json.dumps({"title": f"paper {cid}"}))])
        db.commit()
        db.close()
    for h in lk.HEX:
        db = lk.new_db(
            folder / f"ids-{h}.sqlite",
            "CREATE TABLE ids (sha BLOB PRIMARY KEY, corpusid INTEGER, main INTEGER) WITHOUT ROWID;",
        )
        if h == "a":
            db.execute("INSERT INTO ids VALUES (?, ?, ?)", [bytes.fromhex("ab" * 20), 42, 1])
            db.execute("INSERT INTO ids VALUES (?, ?, ?)", [bytes.fromhex("ac" * 20), 42, 0])
        db.commit()
        db.close()
    db = lk.new_db(
        folder / "arxiv.sqlite", "CREATE TABLE arxiv (arxiv TEXT PRIMARY KEY, corpusid INTEGER) WITHOUT ROWID;"
    )
    db.execute("INSERT INTO arxiv VALUES (?, ?)", ["2106.15928", 4200])
    db.commit()
    db.close()
    return root


def test_lookup_across_shards_and_ids(tmp_path: Path) -> None:
    """Papers are found in whichever shard holds them; paperIds and arXiv IDs resolve; unknown IDs are left out."""
    look = lk.Lookup(make_store(tmp_path))
    assert look.papers([4200, 42, 7]) == {42: {"title": "paper 42"}, 4200: {"title": "paper 4200"}}
    assert look.by_sha(["ab" * 20, "ac" * 20, "0" * 40]) == {"ab" * 20: (42, True), "ac" * 20: (42, False)}
    assert look.by_arxiv(["2106.15928", "9999.99999"]) == {"2106.15928": 4200}
