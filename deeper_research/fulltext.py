"""Fetch the full text of papers into a topic's cache, for verification, and read it by section.

Usage:
  uv run python -m deeper_research.fulltext <topic> <paper-id> [<paper-id> ...] [--refresh]
  uv run python -m deeper_research.fulltext <topic> --abstract [--refresh]
  uv run python -m deeper_research.fulltext show <topic> <paper-id> [<pattern>] [--section <name>]... [--max <tokens>]

Writes graphs/<topic>/fulltext/<id>.txt: the paper's text, verbatim, with a
two-line provenance header. `--abstract` fetches every coreset row whose
`source` is still `abstract`: the rows verification has yet to do. Every
verified row quotes this text (see docs/verification.md).

The text comes from arXiv's HTML rendering, which keeps section headings,
figure and table captions, and equations (as their LaTeX source). Papers whose
LaTeX did not convert to HTML fall back to the PDF's extracted text, with page
markers; that text is noisier, and equations in it are unreliable. A paper
without an arXiv ID (CorpusId:<n>) is fetched from the open-access PDF that
Semantic Scholar lists for it, if there is one; otherwise it cannot be fetched,
and its row stays uncheckable.

The bibliography is dropped, so that a search for a claim's terms cannot hit a
reference title. In HTML it is its own element. In PDF text a cut starts at each
`References` or `Bibliography` heading that a list of references follows, and
ends at the next appendix heading, named ("Appendix") or lettered ("A Proofs"),
or else after the list's last entry, with a note asking for a check by hand. A
line `[bibliography removed]` marks each cut, and the page markers inside it are
kept.

`show` reads a fetched file by section, so that an agent reads only the parts it
needs. With no pattern it prints the outline: every heading with the size of its
section, subsections included, in tokens estimated as characters / 4. With a
pattern, a case-insensitive regular expression, it prints each matching passage
(its paragraph, or a few lines around the match) under its section heading. With
`--section`, it prints whole sections whose heading starts with the name (case
ignored, section numbers optional); with a pattern too, it searches only those.
Output is capped at --max tokens (default 6000), with a note when cut. Passages
are printed verbatim, so they can be quoted, and with the file's line numbers,
to read on from. PDF text has no markup: its sections are its pages (`page 3`)
and the lines that look like headings.

No model is involved, so nothing is paraphrased: an agent reads the outline, the
sections and passages a claim turns on, and quotes them. Requests to arxiv.org are
spaced 15 seconds apart, as its robots.txt asks, others 3, and carry no key or user
identifier. Existing files are kept unless --refresh is passed. A paper with no fetchable
full text is listed in a note, and the exit status stays 0; a failure of arXiv itself, after
retries, exits non-zero. A fetch that would run past the time a step has stops before
the next paper, lists the papers left and exits 4: running the same command again
continues where it stopped, since fetched files are kept.
"""

import datetime
import io
import itertools
import re
import sys
import time
import urllib.error
from collections.abc import Callable
from html.parser import HTMLParser
from pathlib import Path
from typing import cast

from deeper_research.check import ARXIV_ONLY, ID, ROOT, row_id, sections, table_rows
from deeper_research.net import MIN_RETRIES, arxiv_site_turn, get_json, request, time_left

HEADERS = {"User-Agent": "deeper-research fulltext tool"}
PAUSE = 3  # between requests to hosts other than arxiv.org, which keeps its own clock (net.arxiv_site_turn)
RERUN = 4  # the exit status of a fetch stopped by its time budget
TIMEOUT = 60  # seconds for one request; arXiv's pages and PDFs answer in seconds
# The longest one URL can take before net.request gives up near the deadline: the attempts it always makes, each up to
# TIMEOUT, and the waits between them (5 and 10 s); with arxiv.org's 15 s turn, the margin a new paper needs.
WORST_FETCH = (MIN_RETRIES + 1) * TIMEOUT + 15
FAILED = ".failed"  # in the fulltext directory: the papers found unfetchable, one `<id> <date>` per line

# Elements whose content is navigation, styling or bibliography, not the paper.
SKIP_TAGS = {"script", "style", "nav", "header", "footer", "button", "svg", "noscript"}
SKIP_CLASSES = {"ltx_bibliography", "ltx_TOC", "ltx_page_footer", "ltx_page_header"}
BLOCK_TAGS = {"p", "div", "section", "article", "figure", "table", "tr", "li", "ul", "ol", "blockquote", "br"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HEADING_LEVEL = {
    "ltx_title_document": 1,
    "ltx_title_abstract": 2,
    "ltx_title_part": 2,
    "ltx_title_section": 2,
    "ltx_title_appendix": 2,
    "ltx_title_subsection": 3,
    "ltx_title_subsubsection": 4,
    "ltx_title_paragraph": 4,
}

# PDF text has no markup. A references heading is a line of its own, perhaps numbered ("7 References", "VII.
# REFERENCES") or letter-spaced by the extraction ("R EFERENCES").
REFS_HEAD = re.compile(
    r"^(?:(?:\d{1,2}|[IVX]{1,4})\.?\s+)?(?:r\s?eferences(?: and notes)?|bibliography|literature cited|"
    r"works cited)\s*:?$",
    re.I,
)
# What a list of references looks like: numbered entries such as [12]; a year that ends a sentence, as "2022.",
# which an entry has and a body sentence seldom does, since it cites as "(Wei et al., 2022)." or "Wei et al. (2022)."
# with the year inside the parentheses; arXiv identifiers; and venue and locator words, as IEEE style's "vol. 3",
# "pp. 1–9" and "[Online]", ACL style's "pages 1–10", and a journal's volume, issue and pages, as "55(12):1–38".
REF_MARK = re.compile(
    r"^\[\d{1,3}\]|\b(?:19|20)\d\d[a-z]?\.|arXiv preprint|arXiv:\s?\d{4}\.\d|"
    r"[Ii]n Proceedings|\bdoi\b|\[Online\]|\bvol\.\s?\d|\bpp\.\s?\d|\bpages\s\d+\s?[–-]\s?\d|\b\d+\(\d+\):\s?\d",
    re.M,
)
REF_WINDOW = 40  # the lines after a heading in which to count reference marks
REF_START = 8  # the fewest marks in REF_WINDOW lines after a references heading that make it the list's heading
REF_GAP = 8  # the most lines with text and no reference mark inside a list; more, and the list has ended
HEAD_CLEAR = 5  # the lines of prose after a lettered heading that must hold no reference mark
APPENDIX_HEAD = re.compile(
    r"^(?:[A-Z]\.?\s+)?(?:appendix|appendices|a\s?ppendix|supplementary materials?|"
    r"supplemental materials?)\b[^.]{0,80}$",
    re.I,
)
# An appendix headed by its letter alone, as "A Proofs" or "B. PLE as Bayesian Estimation": a capital, then a title
# that does not start with an initial, as the entry "A. A. Rusu, D. Rao, ..." does, and has no comma, no sentence
# break and no final full stop. A wrapped title or a page's running head can look the same, so drop_bibliography
# also asks that no reference mark follow it closely.
LETTER_HEAD = re.compile(r"^[A-Z]\.?\s+(?![A-Z]\.)(?!.*\.\s)[A-Z][^,]{2,80}(?<!\.)$")
PAGE_NUMBER = re.compile(r"^\d{1,4}$")
PAGE = re.compile(r"^\[page (\d+)\]$")
# A section heading in PDF text, a guess: a short numbered title on its own line ("3 Method", "4.2 Ablations"), or one
# of the unnumbered headings most papers share.
PDF_HEAD = re.compile(
    r"^(?:\d{1,2}(?:\.\d{1,2}){0,2}\.?\s+[A-Z][A-Za-z\-]+(?:\s+[A-Za-z][A-Za-z\-:]*){0,7}|"
    r"(?i:abstract|introduction|related work|background|methods?|experiments|results|discussion|"
    r"conclusions?|limitations|broader impacts?|acknowledge?ments|appendix(?:\s+[A-Z])?\b[^.]{0,60}|"
    r"appendices))$"
)
CAP = 6000  # tokens `show` prints by default


class Text(HTMLParser):
    """Flatten arXiv's LaTeXML HTML into plain text with markdown headings.

    Tables come out one row per line, cells separated by ` | `. LaTeXML writes
    rows either as <tr> or as nested spans of class `ltx_tr`, so the parser
    keeps a stack of open elements to find where a row ends.
    """

    out: list[str]
    skip: list[str]
    in_math: int
    open: list[tuple[str, bool]]
    rows: int

    def __init__(self) -> None:
        """Start with no text and no open elements."""
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.in_math = [], [], 0
        self.open, self.rows = [], 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:  # noqa: C901
        """Open an element: skip it, keep an equation's LaTeX, or mark a row, cell, heading, caption or block."""
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.append(tag)
            return
        if tag in SKIP_TAGS or classes & SKIP_CLASSES:
            self.skip.append(tag)
            return
        if self.in_math:
            return
        if tag == "math":
            # An equation is kept as its LaTeX source, which is what a claim
            # about it can be checked against.
            self.out.append(f" ${cast('str', a.get('alttext', '')).strip()}$ ")
            self.in_math = 1
            return
        row = tag == "tr" or "ltx_tr" in classes
        if tag not in VOID_TAGS:
            self.open.append((tag, row))
        level = next((HEADING_LEVEL[c] for c in classes if c in HEADING_LEVEL), None)
        if row:
            self.rows += 1
            self.out.append("\n")
        elif tag in ("td", "th") or "ltx_td" in classes:
            self.out.append(" " if "ltx_eqn_cell" in classes else " | ")
        elif level:
            self.out.append("\n\n" + "#" * level + " ")
        elif tag == "figcaption":
            self.out.append("\n[caption] ")
        elif tag in BLOCK_TAGS:
            # Inside a table row, a paragraph in a cell must not break the row.
            self.out.append(" " if self.rows else "\n")

    def handle_endtag(self, tag: str) -> None:
        """Close an element, ending any table rows still open inside it."""
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.pop()
            return
        if self.in_math:
            if tag == "math":
                self.in_math = 0
            return
        while self.open:
            name, row = self.open.pop()
            if row:
                self.rows -= 1
                self.out.append("\n")
            if name == tag:
                break
        if not self.rows and (tag in BLOCK_TAGS or tag in HEADINGS or tag == "figcaption"):
            self.out.append("\n")

    def handle_data(self, data: str) -> None:
        """Keep text outside skipped elements and equations, with its whitespace collapsed."""
        if not self.skip and not self.in_math:
            # Line breaks in the HTML source are spaces; structure comes from
            # the tags alone.
            self.out.append(re.sub(r"\s+", " ", data))

    def text(self) -> str:
        """Return the text fed so far, from the document title on, with spaces and blank lines collapsed."""
        lines = (re.sub(r"[ \t\u00a0]+", " ", ln).strip() for ln in "".join(self.out).splitlines())
        text = "\n".join(lines)
        # The site's own chrome (banners, a feedback dialog) precedes the
        # paper; start at the document title.
        start = text.find("\n# ")
        text = text[start:] if start >= 0 else text
        return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def get(url: str) -> tuple[int, str, bytes]:
    """Return (status, final URL, body), retrying transient failures; a 404 returns status 404 and an empty body."""
    try:
        if url.startswith("https://arxiv.org/"):
            arxiv_site_turn()
        return request(url, headers=HEADERS, attempts=4, wait=lambda a: 5 * 2**a, timeout=TIMEOUT)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 404, url, b""
        raise


def from_html(aid: str) -> tuple[str, str, str, str | None] | None:
    """Return (URL, kind, text, note) from arXiv's HTML rendering, or None where there is none."""
    status, url, body = get(f"https://arxiv.org/html/{aid}")
    page = body.decode("utf-8", "replace")
    if status != 200 or "ltx_document" not in page:
        return None
    version = re.search(rf"{re.escape(aid)}(v\d+)", page)
    parser = Text()
    parser.feed(page)
    return f"https://arxiv.org/html/{aid}{version.group(1) if version else ''}", "html", parser.text(), None


def pdf_text(body: bytes) -> tuple[str, str] | None:
    """Extract a PDF's text, without its bibliography.

    A PDF's extracted text, with page markers and without its bibliography, and a note on what was cut; or None
    for a file pypdf cannot read, which leaves the paper unfetched rather than halting the run.
    """
    # local: keeps pypdf out of the HTML fetch and of `show`
    from pypdf import PdfReader  # noqa: PLC0415

    # local: keeps pypdf out of the HTML fetch and of `show`
    from pypdf.errors import PyPdfError  # noqa: PLC0415

    try:
        pages = PdfReader(io.BytesIO(body)).pages
        raw = "\n\n".join(f"[page {i}]\n{p.extract_text() or ''}" for i, p in enumerate(pages, 1))
    except PyPdfError:
        return None
    text, note = drop_bibliography(raw)
    return text.strip() + "\n", note


def prose(s: str) -> bool:
    """Whether a stripped line with text could be a sentence.

    It could unless it is a page marker, a page number, or a line of an author list, which has three or more commas,
    as a sentence seldom does.
    """
    return not PAGE.match(s) and not PAGE_NUMBER.match(s) and s.count(",") < 3


def ref_marks(lines: list[str], i: int) -> int:
    """The reference marks in the REF_WINDOW lines after line i."""
    return len(REF_MARK.findall("\n".join(lines[i + 1 : i + 1 + REF_WINDOW])))


def list_end(lines: list[str], start: int) -> int:
    """The line after the last entry of the list of references that starts at line `start`.

    The list runs on while every REF_GAP lines with text hold a reference mark. Blank lines, page markers and page
    numbers do not count, nor do lines with three or more commas, which is what the lines of a long author list look
    like and a sentence seldom does. Its end is the line after the last line with a mark, so an entry's last line,
    such as a URL with no mark of its own, may be left after the cut.
    """
    last, gap = start, 0
    for j in range(start + 1, len(lines)):
        s = lines[j].strip()
        if REF_MARK.search(s):
            last, gap = j, 0
        elif s and prose(s):
            gap += 1
            if gap > REF_GAP:
                break
    return last + 1


def clear_after(lines: list[str], j: int) -> bool:
    """Whether the HEAD_CLEAR lines after line j that count hold no reference mark, as a heading's would.

    A line with a mark counts, and any other line as in list_end, so that a long author list after a running head is
    passed over to the marks of its entry.
    """
    after = (s for ln in lines[j + 1 :] if (s := ln.strip()) and (REF_MARK.search(s) or prose(s)))
    return not any(REF_MARK.search(s) for s in itertools.islice(after, HEAD_CLEAR))


def cut_list(lines: list[str], start: int) -> tuple[int, str]:
    """Where the cut of the list of references headed at line `start` ends, and the note on it.

    It ends at the first appendix heading after the heading: one that names itself, such as "Appendix" or
    "Supplementary material", or a lettered one, such as "A Proofs", that no reference mark follows closely. A heading
    counts only up to REF_WINDOW lines past where the list's marks stop, so that a heading of a later appendix does not
    take an unheaded first one with it. With no such heading, the cut ends at the list's last entry, and the note asks
    for a check by hand, since the last lines of an entry may be left, or text with marks after the list taken.
    """
    last = list_end(lines, start)
    head = next(
        (
            j
            for j in range(start + 1, min(len(lines), last + REF_WINDOW))
            if APPENDIX_HEAD.match(s := lines[j].strip()) or (LETTER_HEAD.match(s) and clear_after(lines, j))
        ),
        None,
    )
    if head is not None:
        return head, f"bibliography cut, lines {start + 1}-{head}; kept from {lines[head].strip()!r}"
    rest = [s for ln in lines[last:] if (s := ln.strip()) and not PAGE.match(s) and not PAGE_NUMBER.match(s)]
    where = f"kept from {rest[0]!r}" if rest else "it ends the text"
    return last, (
        f"bibliography cut, lines {start + 1}-{last}, to its last entry: no appendix heading follows, so check by hand "
        f"that only the list was cut; {where}"
    )


def drop_bibliography(text: str) -> tuple[str, str]:
    """Cut the bibliographies out of PDF text. Returns the text and a note on what was cut.

    A cut starts at each references heading that a list of references follows, so that a line that merely reads
    "References" in the body does not count; a heading inside a list already cut, as one repeated at the top of a
    page, starts none. Where each cut ends is cut_list's. Page markers inside a cut are kept, so that the pages after
    it keep their numbers.
    """
    lines = text.split("\n")
    heads = [i for i, ln in enumerate(lines) if REFS_HEAD.match(ln.strip()) and ref_marks(lines, i) >= REF_START]
    if not heads:
        return text, "no bibliography heading found, nothing cut"
    out: list[str]
    notes: list[str]
    out, notes, pos = [], [], 0
    for start in heads:
        if start < pos:
            continue
        end, note = cut_list(lines, start)
        out += lines[pos:start] + ["[bibliography removed]"] + [ln for ln in lines[start:end] if PAGE.match(ln.strip())]
        notes.append(note)
        pos = end
    return "\n".join(out + lines[pos:]), "; ".join(notes)


def from_pdf(aid: str) -> tuple[str, str, str, str | None] | None:
    """Return (URL, kind, text, note) from arXiv's PDF, or None where there is none or it cannot be read."""
    status, url, body = get(f"https://arxiv.org/pdf/{aid}")
    if status != 200 or not body.startswith(b"%PDF") or not (got := pdf_text(body)):
        return None
    return url, "pdf", *got


def from_open_access(pid: str) -> tuple[str, str, str, str | None] | None:
    """A paper without an arXiv ID: the open-access PDF Semantic Scholar lists for it, if any."""
    rec = get_json("https://api.semanticscholar.org/graph/v1/paper/batch?fields=openAccessPdf", {"ids": [pid]})[0]
    url = ((rec or {}).get("openAccessPdf") or {}).get("url") or ""
    if not url.startswith(("https://", "http://")):
        return None
    try:
        status, final, body = get(url)
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        # A publisher's server refusing or failing is a fact about this paper, not a failure of the run.
        return None
    if status != 200 or not body.startswith(b"%PDF") or not (got := pdf_text(body)):
        return None
    return final, "pdf, open access", *got


def file_of(topic: str, pid: str) -> Path:
    """Return the path of a paper's full-text file in the topic's cache."""
    # Pre-2007 IDs contain a slash (hep-th/9901001), corpus IDs a colon; keep the file name plain.
    return ROOT / "graphs" / topic / "fulltext" / f"{pid.replace('/', '_').replace(':', '_')}.txt"


def abstract_rows(topic: str) -> list[str] | None:
    """The coreset rows still `abstract`-sourced, or None, with a message, where the survey has no coreset to read."""
    path = ROOT / "surveys" / f"{topic}.md"
    secs = sections(path.read_text()) if path.exists() else {}
    if "Coreset" not in secs:
        print(
            f"error: --abstract fetches the coreset rows of surveys/{topic}.md, which "
            + ("has no `## Coreset` section" if path.exists() else "does not exist")
            + "; name the papers to fetch instead"
        )
        return None
    ids: list[str] = []
    for h, c, _, line in table_rows(secs["Coreset"]):
        if h and h[0] == "paper" and c and c[-1] == "abstract" and row_id(line):
            # The condition above makes this ID a str.
            ids.append(cast("str", row_id(line)))
    return list(dict.fromkeys(ids))


# --- reading a fetched file by section ------------------------------------------------------------


def headings(lines: list[str], pdf: bool) -> list[tuple[int, int, str, str]]:
    """A full text's headings, as (line index, level, label, kind).

    HTML text marks its headings in markdown. PDF text has none, so its sections come in two kinds, each running to
    the next heading of its own kind: pages, from the page markers, and lines that look like headings.
    """
    out: list[tuple[int, int, str, str]] = []
    for i, ln in enumerate(lines):
        if m := re.match(r"(#{1,6}) (\S.*)$", ln):
            out.append((i, len(m.group(1)), m.group(2).strip(), "head"))
        elif pdf and (m := PAGE.match(ln.strip())):
            out.append((i, 1, f"page {m.group(1)}", "page"))
        elif pdf and PDF_HEAD.match(ln.strip()):
            number = re.match(r"\d+(?:\.\d+)*", ln.strip())
            out.append((i, 2 + (number.group().count(".") if number else 0), ln.strip(), "head"))
    return out


def section_end(heads: list[tuple[int, int, str, str]], k: int, n: int) -> int:
    """Where the k-th heading's section ends: at the next heading of its kind at the same level or above."""
    _, level, _, kind = heads[k]
    return next((h[0] for h in heads[k + 1 :] if h[3] == kind and h[1] <= level), n)


def answers(label: str, name: str) -> int:
    """Score how well a heading answers to a section name.

    Whether a heading answers to a section name: the name starts the heading, case ignored, with or without the
    heading's number ("3.2", "A", "Appendix B"). Returns 2 where the name ends at a word boundary, 1 for a bare
    prefix, 0 for no match.
    """
    label, name = label.lower(), name.lower().strip()
    bare = re.sub(r"^(?:appendix\s+)?(?:[a-z]|\d+)(?:\.\d+)*\.?\s+", "", label)
    if any(re.match(re.escape(name) + r"(?!\w)", x) for x in (label, bare)):
        return 2
    return 1 if label.startswith(name) or bare.startswith(name) else 0


def passages(lines: list[str], lo: int, hi: int, rx: re.Pattern[str], pdf: bool) -> list[tuple[int, int, int]]:
    """Find the passages in a span of lines that match a pattern.

    The passages in lines lo to hi that match: a whole paragraph where it is short; in a table, the matching rows
    and the table's first row, which usually names the columns; otherwise, as in a long block or anywhere in PDF text,
    whose blocks are pages, the lines around each match. Returns (start, end, first matching line).
    """
    out: list[tuple[int, int, int]]
    out, i = [], lo
    while i < hi:
        if not lines[i].strip():
            i += 1
            continue
        j = i
        while j < hi and lines[j].strip():
            j += 1
        table = lines[i].startswith("|")
        while table and j + 1 < hi and not lines[j].strip() and lines[j + 1].startswith("|"):
            # HTML tables come one row per line with blank lines between: the rows of one table are one block.
            j += 2
            while j < hi and lines[j].strip():
                j += 1
        hits = [k for k in range(i, j) if rx.search(lines[k])]
        if hits and not pdf and j - i <= 12 and sum(len(ln) for ln in lines[i:j]) <= 4000:
            out.append((i, j, hits[0]))
            hits = []
        elif hits and table:
            out += [(k, k + 1, k) for k in dict.fromkeys([i] + hits)]
            hits = []
        for k in hits:
            a, b = max(i, k - 2), min(j, k + 3)
            if out and out[-1][0] >= i and out[-1][1] >= a:
                out[-1] = (out[-1][0], b, out[-1][2])
            else:
                out.append((a, b, k))
        i = j
    return out


# A caption's opening in PDF text: "Table 3:", "TABLE II", "Tab. 3.", "Figure 3a:", "Fig 2 Caption", "Table A.1:",
# "Supplementary Table 1:", "Extended Data Fig. 1 |", and pypdf's "T able 1:". Not "Table 1 shows", which is prose.
PDF_CAPTION = re.compile(
    r"^\s*(?:Supplementary\s+|Extended\s+Data\s+)?(?:T\s?able|TABLE|Tab\.|Figure|FIGURE|Fig\.?)\s*"
    r"(?:[A-Z]\.?\d+|\d+|[IVXL]+)(?:\.\d+)?[a-z]?\s*(?:[:.|]|\s+(?=[A-Z])|$)"
)
# A label that is a number: it opens with a digit or a sign, and its only letters are a unit after it (12%, 0.95 ± 0.1,
# 7B, 19.9M). A name with a digit in it, such as o3, C4, T5 or GPT-4, is not.
NUMERIC = re.compile(r"^[-+−~<>≈±$(]*\d[\d\s.,%±+−×()/<>=~*^†‡–-]*(?:[KMBTkmb]|[KMGT]?B)?[\s%*†‡)]*$")
CAPTION_LINES = 3  # lines a PDF caption is followed to, until its sentence ends


def cells(row: str) -> list[str]:
    """The cells of an HTML table row as `fulltext.py` writes it, `| a | b | c`; a bare `|` is a row of empty cells."""
    return [c.strip() for c in row.strip().strip("|").split("|")]


def labels(values: list[str], most: int = 40, width: int = 60) -> str:
    """Join a table's labels, each cut to `width`; numeric ones are counted, with the first and last, not listed."""
    kept = list(
        dict.fromkeys(v if len(v) <= width else v[: width - 1] + "…" for v in values if v and not NUMERIC.match(v))
    )
    numbers = [v for v in values if v and NUMERIC.match(v)]
    text = "; ".join(kept[:most]) + (f"; … {len(kept) - most} more" if len(kept) > most else "")
    span = f": {numbers[0]} … {numbers[-1]}" if len(numbers) > 1 else f": {numbers[0]}" if numbers else ""
    return " ".join(x for x in (text, f"(+{len(numbers)} numeric{span})" if numbers else "") if x)


def summarise(rows: list[list[str]]) -> str:
    """One table's headers and row labels.

    The headers are the first row, with any spanning row above it (one whose first cell is empty) and any second header
    row below it (likewise), up to three in all. The row labels are the first column whose body cells are mostly not
    numbers, since a table's names are not always in its first column.
    """
    rows = [r for r in rows if any(r)]
    if not rows:
        return "table, empty"
    h = 2 if not rows[0][0] and len(rows) > 1 else 1
    while h < min(len(rows) - 1, 3) and not rows[h][0]:
        h += 1
    head, body = rows[:h], rows[h:]
    width = max(len(r) for r in rows)
    named = [
        k
        for k in range(width)
        if sum(1 for r in body if k < len(r) and r[k] and not NUMERIC.match(r[k])) * 2 > len(body)
    ]
    col = named[0] if named else 0
    columns = labels([c for r in head for c in r])
    rowlabels = labels([r[col] if col < len(r) else "" for r in body])
    where = f" (column {col + 1})" if col else ""
    return f"table, {len(rows)} rows: columns: {columns or '(none)'} | rows{where}: {rowlabels or '(none)'}"


def tables(lines: list[str], spans: list[tuple[int, int]], pdf: bool) -> list[tuple[int, str]]:
    """List the tables and captions in spans of a text, in order: (line index, what to print).

    HTML text: each `[caption]` line, and each table with its headers and row labels (`summarise`), since the models
    and datasets a paper reports are usually named there. PDF text keeps no table columns: its captions are guessed
    from lines that open as captions do (`PDF_CAPTION`), each followed until its sentence ends, up to CAPTION_LINES.
    """
    out: list[tuple[int, str]] = []
    for lo, hi in spans:
        i = lo
        while i < hi:
            line = lines[i]
            if pdf and PDF_CAPTION.match(line):
                text, j = line.strip(), i + 1
                while j < min(hi, i + CAPTION_LINES) and lines[j].strip() and not text.endswith("."):
                    if PDF_CAPTION.match(lines[j]):
                        break
                    text = text[:-1] + lines[j].strip() if text.endswith("-") else f"{text} {lines[j].strip()}"
                    j += 1
                out.append((i, text))
            elif not pdf and line.startswith("[caption]"):
                out.append((i, line.strip()))
            elif not pdf and line.startswith("|"):
                rows, j = [cells(line)], i + 1
                # One row per line, blank lines between: the rows of one table are one run, as in `passages`.
                while j < hi and (
                    lines[j].startswith("|") or (not lines[j].strip() and j + 1 < hi and lines[j + 1].startswith("|"))
                ):
                    if lines[j].startswith("|"):
                        rows.append(cells(lines[j]))
                    j += 1
                out.append((i, summarise(rows)))
                i = j
                continue
            i += 1
    return out


def list_tables(  # noqa: PLR0913
    pid: str, lines: list[str], spans: list[tuple[int, int]], pdf: bool, cap: int, where: Callable[[int], str]
) -> int:
    """Print a fetched paper's tables and captions, up to `cap` tokens, each under its heading; return 0."""
    items = tables(lines, spans, pdf)
    print(
        f"{pid}: {len(items)} tables and captions, each with its first line number and heading; not verbatim, so quote "
        "from the text itself; "
        + (
            "PDF text keeps no table columns, so these are the lines that open as captions do: the rows' text is still "
            "there, so read around each, and search for a caption the PDF text broke differently"
            if pdf
            else "a table's columns are its header rows, its rows the first column of names"
        )
    )
    shown: str | None = None
    budget, printed = cap * 4, 0
    for k, (i, text) in enumerate(items):
        if printed and printed + len(text) > budget:
            print(
                f"\nnote: cut at about {cap:,} tokens; {len(items) - k} more from line {i + 1}, under {where(i)}. "
                "Raise --max, or list a section with --section."
            )
            return 0
        if where(i) != shown:
            shown = where(i)
            print(f"\n{shown}")
            printed += len(shown) + 2
        print(f"[line {i + 1}] {text}")
        printed += len(text) + 1
    return 0


def show(topic: str, pid: str, pattern: str | None, names: list[str], cap: int, listing: bool = False) -> int:  # noqa: C901
    """Print a fetched paper's outline, sections or matching passages, up to `cap` tokens; return the exit status."""
    path = file_of(topic, pid)
    if not path.exists():
        print(
            f"error: no full text for {pid} in graphs/{topic}/fulltext; fetch it first with "
            f"`uv run python -m deeper_research.fulltext {topic} {pid}`"
        )
        return 1
    try:
        rx = re.compile(pattern, re.I) if pattern else None
    except re.error as e:
        print(f"error: the pattern {pattern!r} is not a regular expression: {e}")
        return 2
    lines = path.read_text().split("\n")
    pdf = "(pdf" in lines[0]
    body = lines.index("", 0) + 1 if lines[0].startswith("source:") and "" in lines else 0
    heads = headings(lines, pdf)
    ends = [section_end(heads, k, len(lines)) for k in range(len(heads))]
    size: Callable[[int, int], int] = lambda a, b: sum(len(ln) + 1 for ln in lines[a:b]) // 4  # noqa: E731

    def where(i: int) -> str:
        """The heading a line sits under; in PDF text, its page too."""
        found = [lines[h[0]].strip() for h in heads if h[0] <= i and h[3] == "head"][-1:]
        page = [lines[h[0]].strip() for h in heads if h[0] <= i and h[3] == "page"][-1:]
        return " ".join(page + found) or "(before the first heading)"

    if not pattern and not names and not listing:
        listed = [k for k, h in enumerate(heads) if h[3] == "head"]
        if pdf and len(listed) < 3:
            listed = [k for k, h in enumerate(heads) if h[3] == "page"]
        print(f"{pid}: {lines[0].removeprefix('source: ')}, about {size(body, len(lines)):,} tokens")
        print(
            "tokens: estimated as characters / 4, for the section with its subsections"
            + ("; headings in PDF text are guessed from short numbered lines" if pdf else "")
        )
        print(f"{'line':>6} {'tokens':>7}  heading")
        for k in listed:
            i, level, label, kind = heads[k]
            page = [h[2] for h in heads if h[0] <= i and h[3] == "page"][-1:] if pdf and kind == "head" else []
            print(f"{i + 1:>6} {size(i, ends[k]):>7,}  {'  ' * (level - 1)}{label}" + "".join(f"  ({p})" for p in page))
        print("next: `--section <name>` prints a section, a pattern prints the passages that match it")
        return 0

    # Sections by name: the best-matching headings, each section printed once even where a subsection matches too.
    spans = [(body, len(lines))]
    if names:
        spans = []
        for name in names:
            score = [answers(h[2], name) for h in heads]
            best = max(score, default=0)
            if not best:
                print(
                    f"error: no heading starts with {name!r}; run "
                    f"`uv run python -m deeper_research.fulltext show {topic} {pid}` "
                    f"for the outline"
                )
                return 1
            spans += [(heads[k][0], ends[k]) for k, s in enumerate(score) if s == best]
        spans = sorted(set(spans), key=lambda s: (s[0], -s[1]))
        spans = [s for j, s in enumerate(spans) if not any(a <= s[0] and s[1] <= b for a, b in spans[:j])]

    if listing:
        return list_tables(pid, lines, spans, pdf, cap, where)

    budget, printed = cap * 4, 0
    if not rx:
        for a, b in spans:
            print(f"[lines {a + 1}-{b}, about {size(a, b):,} tokens]")
            for i in range(a, b):
                if printed and printed + len(lines[i]) > budget:
                    print(
                        f"\nnote: cut at about {cap:,} tokens; the section runs on from line {i + 1} to {b}. Raise "
                        f"--max, name a subsection, or read the file from that line."
                    )
                    return 0
                print(lines[i])
                printed += len(lines[i]) + 1
        return 0

    found = [p for a, b in spans for p in passages(lines, a, b, rx, pdf)]
    print(
        f"{len(found)} passage(s) in {pid} match /{pattern}/"
        + (f" in {', '.join(names)}" if names else "")
        + "; each printed under its heading, with its first line number"
    )
    shown: str | None
    rest: list[str]
    shown, rest = None, []
    for a, b, hit in found:
        chunk = "\n".join(lines[a:b])
        if rest or (printed and printed + len(chunk) > budget):
            rest.append(where(hit))
            continue
        if where(hit) != shown:
            shown = where(hit)
            print(f"\n{shown}")
        print(f"[line {a + 1}]\n{chunk}")
        printed += len(chunk) + 1
    if rest:
        print(
            f"\nnote: cut at about {cap:,} tokens; {len(rest)} more passage(s), under: "
            f"{'; '.join(dict.fromkeys(rest))}. Narrow the pattern, name a --section, or raise --max."
        )
    return 0


def show_main(argv: list[str]) -> int:
    """Parse the arguments of `show` and run it; return the exit status, 2 for a usage error."""
    names: list[str]
    pos: list[str]
    names, cap, pos, it = [], str(CAP), [], iter(argv)
    listing = "--tables" in argv
    for a in it:
        key, eq, value = a.partition("=")
        if a == "--tables":
            continue
        if key in ("--section", "--max"):
            value = value if eq else next(it, "")
            if key == "--section":
                names.append(value)
            else:
                cap = value
        elif a.startswith("--"):
            print(f"error: unknown option {a}")
            return 2
        else:
            pos.append(a)
    if len(pos) not in (2, 3) or not all(n.strip() for n in names) or not cap.isdigit() or int(cap) < 1:
        print(
            "usage: uv run python -m deeper_research.fulltext show <topic> <paper-id> [<pattern>] "
            "[--section <name>]... "
            "[--max <tokens>]\n"
            "       uv run python -m deeper_research.fulltext show <topic> <paper-id> --tables [--section <name>]... "
            "[--max <tokens>]"
        )
        return 2
    if listing and len(pos) == 3:
        print(
            "error: --tables lists the tables and captions of the text, or of the --section named; it takes no pattern"
        )
        return 2
    if not ID.match(pos[1]):
        print(f"error: expected a paper ID such as 2408.03314 or CorpusId:6628106; got {pos[1]!r}")
        return 2
    return show(pos[0], pos[1], pos[2] if len(pos) == 3 else None, names, int(cap), listing)


# --- fetching -------------------------------------------------------------------------------------


def main(argv: list[str]) -> int:  # noqa: C901
    """Fetch the named papers' full text, or run `show`; return the exit status."""
    # `show <topic> <id>` reads a fetched file. A topic named `show` can still fetch: there, an ID follows it.
    rest = [a for a in argv[1:] if not a.startswith("--")]
    if argv[:1] == ["show"] and rest and not ID.match(rest[0]):
        return show_main(argv[1:])
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    topic, ids = args[0], args[1:]
    if "--abstract" in argv:
        rows = abstract_rows(topic)
        if rows is None:
            return 2
        ids += rows
    bad = [i for i in ids if not ID.match(i)]
    if bad or not ids:
        print(f"error: expected paper IDs such as 2408.03314, hep-th/9901001 or CorpusId:6628106; got {bad or 'none'}")
        return 2

    out = ROOT / "graphs" / topic / "fulltext"
    out.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    failed: list[str]
    failed, first = [], True
    marks = out / FAILED
    gone = {ln.split()[0] for ln in (marks.read_text().splitlines() if marks.exists() else []) if f" {today}" in ln}
    todo = []
    for aid in dict.fromkeys(ids):
        path = file_of(topic, aid)
        # A rerun the same day takes only what is still to do, under --refresh too: never a file it fetched today,
        # nor a paper it found unfetchable today, so that each run makes progress.
        done = path.exists() and ("--refresh" not in argv or f"fetched: {today}" in path.read_text()[:200])
        if aid in gone:
            failed.append(aid)
            print(f"missing  {aid}: found unfetchable earlier today")
        elif done:
            print(f"cached   {aid}")
        else:
            todo.append(aid)
    for n, aid in enumerate(todo):
        path = file_of(topic, aid)
        if not first and time_left() < WORST_FETCH:
            left = todo[n:]
            print(
                f"rerun:   time budget reached; {len(left)} paper(s) not fetched yet: {left}. Run the same command "
                "again: what this run fetched, or found unfetchable, is not fetched again today."
            )
            return RERUN
        if not first and not ARXIV_ONLY.match(aid):
            time.sleep(PAUSE)
        first = False
        if ARXIV_ONLY.match(aid):
            got = from_html(aid)
            if got is None:
                got = from_pdf(aid)
        else:
            got = from_open_access(aid)
        if got is None:
            failed.append(aid)
            with marks.open("a") as f:
                f.write(f"{aid} {today}\n")
            print(f"missing  {aid}: " + ("no HTML or PDF on arXiv" if ARXIV_ONLY.match(aid) else "no open-access PDF"))
            continue
        url, kind, text, note = got
        path.write_text(f"source: {url} ({kind})\nfetched: {today}\n\n{text}")
        heads = sum(1 for ln in text.splitlines() if ln.startswith("## "))
        print(
            f"{kind:<8} {aid}: {len(text):,} chars (about {len(text) // 4:,} tokens), "
            + (note if note else f"{heads} sections")
        )
    if failed:
        # Not an error: these rows stay uncheckable (docs/verification.md, "Outcomes"). The exit status is 0, so that
        # only a real failure, such as arXiv itself not answering, halts the pass (H3).
        print(f"note:    {len(failed)} paper(s) have no fetchable full text: {failed}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
