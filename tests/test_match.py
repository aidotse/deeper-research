"""Matching clusters across a recluster (deeper_research/match.py, `match`), and its printout in cluster.py.

The audit finding E159: a part split off a matched cluster was labelled `reshuffled`, "drawn from several old clusters,
none of them a majority", though every one of its papers came from one old cluster.
"""

from deeper_research import cluster
from deeper_research.match import match


def clustering(**sizes: tuple[str, int, int]) -> dict[str, str]:
    """{paper: cluster} from cluster=(paper prefix, first index, count) blocks."""
    out = {}
    for c, (prefix, start, n) in sizes.items():
        out.update({f"{prefix}{i}": c for i in range(start, start + n)})
    return out


# E159's case: old c1, 116 papers, became new c3 (66 of them) and new c4 (the other 50); old c2 stayed whole.
OLD = clustering(c1=("p", 0, 116), c2=("q", 0, 40))
NEW = clustering(c3=("p", 0, 66), c4=("p", 66, 50), c1=("q", 0, 40))


def test_part_split_off_a_matched_cluster_is_split() -> None:
    """A part split off a matched cluster is `split`, listed under the old cluster's `split off`."""
    old, new, _ = match(OLD, NEW)
    assert old["c1"]["case"] == "matched"
    assert old["c1"]["to"] == ["c3"]
    assert old["c1"]["split off"] == ["c4"]
    assert new["c4"]["case"] == "split"
    assert new["c4"]["from"] == ["c1"]
    assert new["c4"]["share"] == 1.0


def test_split_off_printed_as_such() -> None:
    """The printout names the part split off, and what became of the rest."""
    old, new, frags = match(OLD, NEW)
    lines = cluster.match_lines({"old": old, "new": new, "fragments": frags})
    assert "  c4: split from c1 (100%)" in lines
    assert lines[-1] == "  changes: c4 split off c1 (matched c3)"


def test_cluster_of_new_papers_is_still_new() -> None:
    """A cluster mostly of new papers is still `new`."""
    new_papers = clustering(c3=("p", 0, 116), c1=("q", 0, 40), c5=("n", 0, 30))
    new_papers.update({f"p{i}": "c5" for i in range(10)})  # 10 old papers among 30 new
    _, new, _ = match(OLD, new_papers)
    assert new["c5"]["case"] == "new"


def test_cluster_drawn_from_several_is_still_reshuffled() -> None:
    """A cluster drawn from several old clusters, none a majority, is still `reshuffled`."""
    old = clustering(a=("p", 0, 30), b=("q", 0, 30), c=("r", 0, 30))
    # x takes 10 papers from each old cluster, none of them a majority of x.
    new = clustering(a=("p", 0, 20), b=("q", 0, 20), c=("r", 0, 20))
    new.update({f"{p}{i}": "x" for p in "pqr" for i in range(20, 30)})
    _, out, _ = match(old, new)
    assert out["x"]["case"] == "reshuffled"


def test_true_split_unchanged() -> None:
    """An old cluster that matched nothing and became three is still `split`, with no `split off`."""
    # Old c1 matches nothing, no third of it being a majority: its thirds make up three new clusters.
    old = clustering(c1=("p", 0, 60))
    new = clustering(a=("p", 0, 20), b=("p", 20, 20), c=("p", 40, 20))
    o, n, _ = match(old, new)
    assert o["c1"]["case"] == "split"
    assert sorted(o["c1"]["to"]) == ["a", "b", "c"]
    assert "split off" not in o["c1"]
    assert n["a"]["case"] == n["b"]["case"] == n["c"]["case"] == "split"


def test_split_off_a_vanished_cluster_printed_without_a_target() -> None:
    """A part split off an old cluster whose rest scattered reads `(vanished)`, with no empty target."""
    old = clustering(a=("p", 0, 30), b=("q", 0, 30), c=("r", 0, 30))
    # x holds 10 of a's papers, a majority of x; a's other 20 scatter into b and c, so a has no majority anywhere.
    new = clustering(b=("q", 0, 30), c=("r", 0, 30), x=("p", 0, 10))
    new.update({f"p{i}": "b" for i in range(10, 20)})
    new.update({f"p{i}": "c" for i in range(20, 30)})
    o, n, frags = match(old, new)
    assert o["a"]["case"] == "vanished"
    assert n["x"]["case"] == "split"
    assert "x split off a (vanished)" in cluster.match_lines({"old": o, "new": n, "fragments": frags})[-1]
