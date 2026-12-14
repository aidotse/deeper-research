"""`deeper_research/fulltext.py show --tables`: the tables and captions of a fetched text, where models are named."""

from pathlib import Path

import pytest

from deeper_research import fulltext, gates

HTML = """source: arXiv HTML, fetched 2026-12-01

## 1 Introduction

The setup queries GPT-3.5 and GPT-4o-mini.

[caption] Figure 1: An overview.

## Appendix F RAG

### F.1 Experiment Setup

| Models | Knowledge Cutoff | Temperature

| GPT-3.5 | September 2021 | 1.0

| DeepSeek-V3 | July 2024 | 1.0

[caption] Table 8: LLM parameters used in RAG simulations.

| Y | Direct | RAG (Gem3)

| 20 | 75.86% | 85.63%

| 21 | 71.74% | 82.56%
"""

PDF = """source: arXiv PDF (pdf), fetched 2026-12-01

[page 1]
1 Introduction
Body text that mentions Table 1 in passing.
Table 1: FID for minority and majority data, trained on MNIST with a Variational Au-
toencoder.
Figure 2 . PLE is more stable.
"""


def run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str, *args: str) -> int:
    """Write `text` as paper 2503.02879's full text in a scratch topic, run `show` on it, and return its status."""
    monkeypatch.setattr(fulltext, "ROOT", tmp_path)
    path = fulltext.file_of("t", "2503.02879")
    path.parent.mkdir(parents=True)
    path.write_text(text)
    return fulltext.show_main(["t", "2503.02879", *args])


def test_html_tables_and_captions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Each caption, and each table with its column headers and row labels, under its heading, in order."""
    code = run(tmp_path, monkeypatch, HTML, "--tables")
    out = capsys.readouterr().out
    assert code == 0
    assert out.splitlines()[0].startswith("2503.02879: 4 tables and captions")
    assert "[line 7] [caption] Figure 1: An overview." in out
    models = "table, 3 rows: columns: Models; Knowledge Cutoff; Temperature | rows: GPT-3.5; DeepSeek-V3"
    assert models in out
    assert "columns: Y; Direct; RAG (Gem3) | rows: (+2 numeric: 20 … 21)" in out
    assert out.index("F.1 Experiment Setup") < out.index("DeepSeek-V3") < out.index("Table 8:")
    # The body's own prose is not listed.
    assert "The setup queries" not in out


def test_pdf_captions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """In PDF text, lines that open with "Table N" or "Figure N" are listed, and a mention in prose is not."""
    code = run(tmp_path, monkeypatch, PDF, "--tables")
    out = capsys.readouterr().out
    assert code == 0
    assert "PDF text keeps no table columns" in out
    # Followed to the end of its sentence, with the word broken across lines joined.
    assert "Table 1: FID for minority and majority data, trained on MNIST with a Variational Autoencoder." in out
    assert "Figure 2 . PLE is more stable." in out
    assert "mentions Table 1" not in out


def test_cut_at_the_cap(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Past --max, the listing stops and says how many items are left."""
    code = run(tmp_path, monkeypatch, HTML, "--tables", "--max", "10")
    out = capsys.readouterr().out
    assert code == 0
    assert "note: cut at about 10 tokens; 3 more from line" in out


def test_pattern_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """--tables lists, it does not search: a pattern is a usage error."""
    assert run(tmp_path, monkeypatch, HTML, "--tables", "RAG") == 2
    assert "it takes no pattern" in capsys.readouterr().out


def test_one_section(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """With --section, only that section's tables and captions are listed, so a long appendix can be read in parts."""
    assert run(tmp_path, monkeypatch, HTML, "--tables", "--section", "F.1") == 0
    out = capsys.readouterr().out
    assert "3 tables and captions" in out
    assert "Figure 1" not in out


def test_table_shapes() -> None:
    """Spanning and second header rows, bare `|` rows, and names in a column other than the first."""
    lines = [
        "| | | Additions | |",
        "",
        "| Model | Controls | AI | Human",
        "",
        "| 19.9M | 3 | 4 | 5",
        "",
        "|",
        "",
        "| 973M | 3 | 4 | 5",
        "",
        "after",
        "",
        "| | Precision | Recall",
        "",
        "| | O | G | O",
        "",
        "| AR | 0.869 | 0.891 | 0.854",
        "",
        "| 1 | 12 | os, sys, re",
        "",
        "| 2 | 7 | numpy, scipy",
    ]
    found = fulltext.tables(lines, [(0, len(lines))], pdf=False)
    assert [i for i, _ in found] == [0, 12]
    first, second = found[0][1], found[1][1]
    assert first == "table, 4 rows: columns: Additions; Model; Controls; AI; Human | rows: (+2 numeric: 19.9M … 973M)"
    assert second.startswith("table, 5 rows: columns: Precision; Recall; O; G | rows (column 3): ")
    assert "os, sys, re; numpy, scipy" in second


@pytest.mark.parametrize(
    "line",
    [
        "Table A.1: Appendix results.",
        "TABLE II: IEEE style.",
        "TABLE I",
        "Tab. 3: Short form.",
        "Table 1 Summary of the runs (Springer style)",
        "Fig 3: No full stop after Fig.",
        "Fig. 2 Caption with no colon",
        "Figure 3a: A panel.",
        "Supplementary Table 1: Extra.",
        "Extended Data Fig. 1 | Nature style.",
        "T able 1: pypdf's split.",
    ],
)
def test_pdf_caption_styles(line: str) -> None:
    """The caption styles of arXiv and publisher PDFs."""
    assert fulltext.PDF_CAPTION.match(line)


@pytest.mark.parametrize(
    "line", ["Table 1 shows the results.", "Figure 2 below plots it.", "Tables of results follow."]
)
def test_pdf_prose_is_not_a_caption(line: str) -> None:
    """A sentence that opens with a table's name, in lower case after it, is prose."""
    assert not fulltext.PDF_CAPTION.match(line)


@pytest.mark.parametrize(
    ("value", "numeric"),
    [
        ("20", True),
        ("85.34%", True),
        ("0.95 ± 0.1", True),
        ("7B", True),
        ("19.9M", True),
        ("973M†", True),
        ("o3", False),
        ("C4", False),
        ("T5", False),
        ("F1", False),
        ("GPT-4o-mini", False),
        ("Y", False),
    ],
)
def test_numeric_labels(value: str, numeric: bool) -> None:
    """A label is a number only if it opens with one and its only letters are a unit; a name like o3 or C4 is kept."""
    assert bool(fulltext.NUMERIC.match(value)) is numeric


def test_long_label_lists() -> None:
    """Past 40 labels the rest are counted, and a label past 60 characters is cut."""
    out = fulltext.labels([f"Model {i}" for i in range(45)] + ["x" * 70])
    assert out.endswith("; … 6 more")
    assert fulltext.labels(["x" * 70]) == "x" * 59 + "…"


def test_evidence_parser_ignores_the_tables_line() -> None:
    """The evidence file's `Tables:` line, under its heading, is not read as an entry by the gates."""
    text = (
        "# Evidence: 2503.02879\n\nTables: 95 listed; not in the setup: DeepSeek-V3 (Table 8)\n\n"
        '- `result` — full-text, 5.2 RAG — "the accuracy of responses based on ChatGPT-processed pages"\n'
    )
    entries = gates.evidence_entries(text)
    assert len(entries) == 1
    assert entries[0][0] == ["result"]
