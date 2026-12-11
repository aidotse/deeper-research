"""Telling records of one paper apart from different papers: `check.same_title` and `screen.Papers`."""

from pathlib import Path

import pytest

from deeper_research import screen
from deeper_research.check import same_title, words
from deeper_research.screen import Papers, abstract_cell, tldr_cell, verdict_table


@pytest.mark.parametrize(
    ("a", "b"),
    [
        # one venue version's word changed, from the model-collapse candidates of 2026-10-13 (E24)
        (
            "Multilingual Arbitrage: Optimizing Data Pools to Accelerate Multilingual Progress",
            "Multilingual Arbitration: Optimizing Data Pools to Accelerate Multilingual Progress",
        ),
        # case and punctuation
        ("Self-Consuming Generative Models Go MAD", "Self-consuming generative models go MAD."),
        # text extraction that splits words
        ("S ELF -I MPROVING Diffusion Models", "Self-Improving Diffusion Models"),
        # spaces dropped, under four words
        ("Model Collapse", "ModelCollapse"),
    ],
)
def test_same_paper(a: str, b: str) -> None:
    """Two titles of one paper match, either way round."""
    assert same_title(words(a), words(b))
    assert same_title(words(b), words(a))


@pytest.mark.parametrize(
    ("a", "b"),
    [
        # the closest pair of different papers on the calibration data
        ("Attention is all you need", "Intention is all you need"),
        # a comment on a paper is another paper
        ("Comment on: Self-Consuming Generative Models Go MAD", "Self-Consuming Generative Models Go MAD"),
        # under four words, only an exact match counts
        ("Model Collapse Demystified", "Model Collapse Revisited"),
        # renamed versions are a known limit, recorded under E24: too far apart to match
        (
            "Beyond Model Collapse: Scaling Up with Synthesized Data Requires Reinforcement",
            "Beyond Model Collapse: Scaling Up with Synthesized Data Requires Verification",
        ),
        ("", "Model Collapse"),
    ],
)
def test_different_papers(a: str, b: str) -> None:
    """Titles of different papers, or too far apart to call one, do not match."""
    assert not same_title(words(a), words(b))


def test_papers_find_by_id_and_title() -> None:
    """A record matches an indexed paper by any shared ID, or by its title; the match names the paper's label."""
    p = Papers()
    p.add("p1", ["2305.17493", "CorpusId:1"], "The Curse of Recursion: Training on Generated Data Makes Models Forget")
    p.add("p2", [None], "Multilingual Arbitrage: Optimizing Data Pools to Accelerate Multilingual Progress")
    assert p.find(["CorpusId:1"], "Another title") == (True, "p1")
    assert p.find([None, "x"], "the curse of recursion training on generated data makes models forget") == (True, "p1")
    assert p.find([], "Multilingual Arbitration: Optimizing Data Pools to Accelerate Multilingual Progress") == (
        True,
        "p2",
    )
    assert p.find(["CorpusId:2"], "Attention is all you need") == (False, None)
    assert p.find([], None) == (False, None)


def test_papers_first_label_wins() -> None:
    """An ID or title indexed twice keeps its first label; the constructor indexes under None."""
    p = Papers(["2305.17493"], ["Model Collapse"])
    p.add("later", ["2305.17493"], "Model Collapse")
    assert p.find(["2305.17493"], None) == (True, None)
    assert p.find([], "model collapse") == (True, None)


def test_verdict_table(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """`verdicts` prints every row without its abstract, escaped pipes kept, and counts the verdicts."""
    sheet = tmp_path / "expand-screen.md"
    head = "| # | s2 | title | abstract | in scope | reason |\n| -- | -- | -- | -- | -- | -- |\n"
    rows = [
        f"| 1 | {'a' * 40} | Self-Consuming Models | A long abstract. | yes | recursive training loop |",
        f"| 2 | {'b' * 40} | A \\| B Tests | Another abstract. | no | unrelated field |",
        f"| 3 | {'c' * 40} | Third Paper | Third abstract. | maybe | unsure |",
    ]
    sheet.write_text("# Sheet\n\n" + head + "\n".join(rows) + "\n")
    assert verdict_table(sheet, "collect") == 0
    out = capsys.readouterr().out
    assert "abstract" not in out.lower()
    assert "| 1 | Self-Consuming Models | yes | recursive training loop |" in out
    assert "| 2 | A \\| B Tests | no | unrelated field |" in out
    assert "| 3 | Third Paper | maybe | unsure |" in out
    assert "3 row(s): 1 yes, 1 no, 1 unjudged" in out


@pytest.mark.parametrize(
    ("abstract", "kept"),
    [
        ("and", False),
        (",", False),
        ("See the full text.", False),
        ("A" * 39, False),
        ("A" * 40, True),
        ("How large language models are influencing online communities.", True),
        ("Documentation to facilitate communication between dataset creators and consumers", True),
        ("大規模言語モデルが生成したテキストを再び学習に用いると、出力の多様性が世代ごとに失われることを示す。", True),
    ],
)
def test_stub_abstract_counts_as_none(abstract: str, kept: bool) -> None:
    """A stub abstract, under five words and 40 characters, counts as none; a short real one is kept.

    So is one in a language written without spaces, which has few words but many characters.
    """
    assert (abstract_cell(abstract) != "") is kept


def test_stub_tldr_counts_as_none() -> None:
    """The stub rule applies to Semantic Scholar's tldr too, which then fills no abstract cell."""
    assert tldr_cell({"tldr": {"text": "and"}}) == ""
    assert tldr_cell({"tldr": {"text": "It studies collapse in recursive training."}}) != ""


def test_left_pool_reads_a_kept_corpus_id_whole() -> None:
    """A record merged into a CorpusId is read as merged into that whole ID, not into `CorpusId` (the review of E54)."""
    text = (
        "| paper | date | reason |\n| -- | -- | -- |\n"
        "| [A](https://api.semanticscholar.org/CorpusId:111) | 2026-12-11 | "
        f"{screen.MERGED}CorpusId:222{screen.MERGED_TAIL} (docs/formats.md) |\n"
        "| [B](https://arxiv.org/abs/2401.00002) | 2026-12-11 | "
        f"{screen.REMOVED}, 2026-12-11: out of scope |\n"
    )
    assert screen.left_pool(text) == ({"CorpusId:111": "CorpusId:222"}, {"2401.00002"})
