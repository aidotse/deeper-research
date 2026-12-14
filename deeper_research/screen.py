"""Screening sheets: the tables on which a `survey-pass` agent marks candidates in or out of scope.

No command line of its own. Two scripts write a sheet and judge it through this module:

  deeper_research/expand.py   graphs/<topic>/expand-screen.md   expansion's candidates (docs/process.md,
                                                                "Step 2: expand")
  deeper_research/fringe.py   graphs/<topic>/fringe-screen.md   the fringe routes' candidates ("Fringe routes")

A sheet is a markdown table with, among its columns, `s2` (the Semantic Scholar paper ID), `title`, `abstract`,
`in scope` and `reason`. `judge` writes verdicts into it from stdin, one `<s2><TAB>yes|no|maybe<TAB><reason>` per
line. It refuses the whole batch if any line names an s2 ID not on the sheet, gives a verdict other than yes, no or
maybe, judges a row twice differently, or gives a `yes` or `no` a reason of fewer than two words. It holds a lock on
the sheet while it reads and writes, so that agents judging disjoint rows may run at once. A `maybe` parks a row: it
counts as unjudged, for the add step and for the G1 gate alike, until it becomes `yes` or `no`.

It also reads which papers left the pool, from the reasons in graphs/<topic>/rejected.md that
deeper_research/assign.py `merge` and `remove` write (`left_pool`), for the G1 gate and the add steps.
"""

import fcntl
import os
import re
import sys
from collections.abc import Iterable
from pathlib import Path

from deeper_research.check import ROOT, cells_of, row_id, same_title, sections, table_rows, words

VERDICTS = ("yes", "no", "maybe")
S2_ID = re.compile(r"[0-9a-f]{40}")
# The reasons deeper_research/assign.py writes into rejected.md for a paper that left the pool (docs/formats.md, "Paper
# IDs"): a second record merged into the pool paper that stands for it, and a paper the user took out of scope (H12).
MERGED, MERGED_TAIL = "merged into ", ": another record of the same paper"
REMOVED = "removed from the pool by the user's decision (H12)"
# Anchored on the tail, since a kept CorpusId has a colon of its own.
MERGED_REASON = re.compile(re.escape(MERGED) + r"(\S+)" + re.escape(MERGED_TAIL))


def left_pool(rejected: str | None) -> tuple[dict[str, str], set[str]]:
    """({merged record: the pool paper it was merged into}, {papers removed by the user}) from rejected.md's text."""
    merged: dict[str, str]
    removed: set[str]
    merged, removed = {}, set()
    for h, c, _, line in table_rows(rejected or ""):
        pid = row_id(line)
        if not (h and h[0] == "paper" and pid and len(c) >= 3):
            continue
        if m := MERGED_REASON.match(c[2]):
            merged[pid] = m.group(1)
        elif c[2].startswith(REMOVED):
            removed.add(pid)
    return merged, removed


def title_key(title: str) -> str:
    """A title reduced to its lower-case words, for matching two records of one paper."""
    return " ".join(words(title))


class Papers:
    """An index of papers, by their IDs and titles.

    Records of papers, to tell whether another record is one of them: it shares an arXiv or corpus ID with one, or
    its title is the same by `check.same_title`. Semantic Scholar can keep a preprint and its venue version as two
    records, under titles a word apart.
    """

    ids: dict[str, str | None]
    flat: dict[str, str | None]
    by_first: dict[str, list[tuple[list[str], str | None]]]

    def __init__(self, ids: Iterable[str | None] = (), titles: Iterable[str | None] = ()) -> None:
        """Index papers by `ids` and `titles`, all under the label None."""
        self.ids, self.flat, self.by_first = {}, {}, {}
        self.add(None, ids, *titles)

    def add(self, label: str | None, ids: Iterable[str | None], *titles: str | None) -> None:
        """Index a paper under `label` (returned by `find`), by its IDs and any number of titles."""
        for x in ids:
            if x:
                self.ids.setdefault(x, label)
        for t in titles:
            w = words(t or "")
            if w:
                self.flat.setdefault("".join(w), label)
                self.by_first.setdefault(w[0], []).append((w, label))

    def find(self, ids: Iterable[str | None], title: str | None) -> tuple[bool, str | None]:
        """(True, label) for the first indexed paper this record matches, else (False, None)."""
        for x in ids:
            if x and x in self.ids:
                return True, self.ids[x]
        w = words(title or "")
        if not w:
            return False, None
        if "".join(w) in self.flat:
            return True, self.flat["".join(w)]
        for v, label in self.by_first.get(w[0], []):
            if same_title(w, v):
                return True, label
        return False, None


def pool_titles(topic: str) -> set[str]:
    """The pool's titles, as title keys, from the survey's Pool table.

    A collector leaves out a candidate whose title
    matches one: it is most likely a second Semantic Scholar record of a pool paper, such as its venue version.
    """
    text = (ROOT / "surveys" / f"{topic}.md").read_text()
    return {title_key(c[0]) for h, c, _, _ in table_rows(sections(text).get("Pool", "")) if h and h[0] == "paper"}


def clean(s: str | None) -> str:
    """Text as one line for a sheet's cell: whitespace runs as one space, `|` as `/`, None as empty."""
    return re.sub(r"\s+", " ", s or "").replace("|", "/").strip()


# The label of a sheet's abstract cell that holds Semantic Scholar's tldr instead, for a paper with no abstract.
TLDR = "TLDR (Semantic Scholar's model-written summary; the paper has no abstract):"


# A reference list given as a paper's abstract, as Semantic Scholar gives for some: it opens with an author in citation
# form, "Surname, I.," (the comma after the initials tells it from "Recently, A. Smith"), and names at least three in
# its first 400 characters; or it opens with a numbered "[1]".
CITATION_AUTHOR = re.compile(r"\b[A-Z][\w'’-]+, (?:[A-Z]\.\s?){1,3}")
CITATION_FIRST = re.compile(r"\W*[A-Z][\w'’-]+, (?:[A-Z]\.\s?){1,3},")
CITATION_NUMBERED = re.compile(r"\s*\[1\]\s")


def citation_list(t: str) -> bool:
    """Whether an abstract opens with a reference list rather than a summary of the paper."""
    if CITATION_NUMBERED.match(t):
        return True
    return bool(CITATION_FIRST.match(t)) and len(CITATION_AUTHOR.findall(t[:400])) >= 3


# An abstract shorter than this, in words and in characters both, is a stub no one can judge a paper from: Semantic
# Scholar gives `and` for some. The characters keep a real abstract in a language written without spaces.
MIN_ABSTRACT_WORDS = 5
MIN_ABSTRACT_CHARS = 40


def stub(t: str) -> bool:
    """Whether a cleaned abstract is too short to judge from: fewer than MIN_ABSTRACT_WORDS words and characters."""
    return len(t.split()) < MIN_ABSTRACT_WORDS and len(t) < MIN_ABSTRACT_CHARS


def abstract_cell(s: str | None) -> str:
    """An abstract as a sheet's cell (`clean`), or empty if it is none.

    None: it has no letter (Semantic Scholar gives `,` for some), it is a stub (`stub`, such as `and`), or it opens with
    a reference list (`citation_list`).
    """
    t = clean(s)
    return t if re.search(r"[^\W\d_]", t) and not stub(t) and not citation_list(t) else ""


def tldr_cell(rec: dict[str, object] | None) -> str:
    """A Semantic Scholar record's tldr, labelled by TLDR, for the abstract cell of a paper with none; else empty."""
    tldr = (rec or {}).get("tldr")
    t = abstract_cell(tldr.get("text") if isinstance(tldr, dict) else None)
    return f"{TLDR} {t}" if t else ""


def sheet_rows(text: str) -> list[tuple[int, list[str], list[str]]]:
    """(line index, header, cells) for each candidate row of a screening sheet, its columns located by name."""
    header: list[str] | None
    out: list[tuple[int, list[str], list[str]]]
    header, out = None, []
    for i, line in enumerate(text.splitlines()):
        if not line.startswith("|"):
            header = None
        elif header is None:
            header = cells_of(line)
        elif not line.startswith("| --"):
            cells = cells_of(line)
            if "s2" in header and len(cells) >= len(header) and S2_ID.fullmatch(cells[header.index("s2")]):
                out.append((i, header, cells))
    return out


def verdicts(text: str | None) -> dict[str, tuple[str, str]]:
    """{s2: (verdict, reason)} for every candidate row of a sheet, the verdict lower-cased."""
    return {
        cells[h.index("s2")]: (cells[h.index("in scope")].strip().lower(), cells[h.index("reason")].strip())
        for _, h, cells in sheet_rows(text or "")
    }


def judged(verdict: str, reason: str) -> bool:
    """Whether a screening row is judged: `yes` or `no` (not `maybe`), with a reason of at least two words.

    The add
    steps (deeper_research/assign.py) and the G1 gate use the same test.
    """
    return verdict.startswith(("yes", "no")) and len(words(reason)) >= 2


def verdict_table(path: Path, hint: str) -> int:
    """Print the sheet at `path` without its abstracts: each row's number, title, verdict and reason, in sheet order.

    For reconciling a sheet's verdicts once it is screened (docs/process.md, "Reconciling the verdicts"): a reader
    groups the rows that turn on one scope question, from about 30 tokens a row rather than the sheet's 200. `hint`
    names the command that writes the sheet.
    """
    if not path.exists():
        sys.exit(f"no {path.relative_to(ROOT)}; run {hint} first")
    rows = sheet_rows(path.read_text())
    now = verdicts(path.read_text()).values()
    yes = sum(1 for v, r in now if judged(v, r) and v.startswith("yes"))
    no = sum(1 for v, r in now if judged(v, r) and v.startswith("no"))
    try:
        print("| # | title | in scope | reason |\n| -- | -- | -- | -- |")
        for _, h, cells in rows:
            shown = [cells[h.index(k)] if k in h else "" for k in ("#", "title", "in scope", "reason")]
            print("| " + " | ".join(c.replace("\0", "\\|") for c in shown) + " |")
        print(f"\n{len(rows)} row(s): {yes} yes, {no} no, {len(rows) - yes - no} unjudged")
        sys.stdout.flush()
    except BrokenPipeError:
        # The reader, such as `head`, closed the pipe: stop quietly. Python's recipe: point stdout at devnull, so that
        # the flush at exit does not raise again.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return 0


def write_verdicts(
    lines: list[str], rows: dict[str, tuple[int, list[str], list[str]]], given: dict[str, tuple[str, str]]
) -> tuple[int, int]:
    """Write {s2: (verdict, reason)} into a sheet's lines, in place; returns (rows written, of which replaced)."""
    written, replaced = 0, 0
    for s, (v, reason) in given.items():
        i, h, cells = rows[s]
        before = (cells[h.index("in scope")].strip().lower(), cells[h.index("reason")].strip())
        if before == (v, reason):
            continue
        replaced += bool(before[0])
        cells[h.index("in scope")], cells[h.index("reason")] = v, reason
        lines[i] = "| " + " | ".join(c.replace("\0", "\\|") for c in cells) + " |"
        written += 1
    return written, replaced


def set_verdicts(path: Path, given: dict[str, tuple[str, str]]) -> int:
    """Write {s2: (verdict, reason)} into the sheet at `path`, under its lock; returns the rows written.

    For deeper_research/assign.py `remove`, which re-judges a paper the user took out of scope. Every s2 must be a row
    of the sheet.
    """
    with open(path, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # released when the file closes
        lines = f.read().splitlines()
        rows = {cells[h.index("s2")]: (i, h, cells) for i, h, cells in sheet_rows("\n".join(lines))}
        written = write_verdicts(lines, rows, given)[0]
        if written:
            f.seek(0)
            f.write("\n".join(lines) + "\n")
            f.truncate()
    return written


def judge(path: Path, hint: str) -> int:  # noqa: C901
    """Write the verdicts on stdin into the sheet at `path`. `hint` names the command that writes the sheet."""
    if not path.exists():
        sys.exit(f"no {path.relative_to(ROOT)}; run {hint} first")
    given: dict[str, tuple[str, str]]
    problems: list[str]
    given, problems = {}, []
    lines_in = list(sys.stdin)
    with open(path, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # released when the file closes
        lines = f.read().splitlines()
        rows = {cells[h.index("s2")]: (i, h, cells) for i, h, cells in sheet_rows("\n".join(lines))}
        # Check every line before writing any, so that a batch is written whole or not at all.
        for n, line in enumerate(lines_in, 1):
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t", 2)
            if len(parts) < 3:
                problems.append(f"line {n}: expected `<s2><TAB>yes|no|maybe<TAB><reason>`")
                continue
            s, v, reason = parts[0].strip(), parts[1].strip().lower(), clean(parts[2])
            if s not in rows:
                problems.append(f"line {n}: {s!r} is not an s2 ID on the sheet")
            elif v not in VERDICTS:
                problems.append(f"line {n}: verdict {parts[1].strip()!r} is not one of {', '.join(VERDICTS)}")
            elif not reason:
                problems.append(f"line {n}: {s} has no reason")
            elif v != "maybe" and len(words(reason)) < 2:
                problems.append(f"line {n}: {s} needs a reason of at least two words, tied to the topic")
            elif given.get(s, (v, reason)) != (v, reason):
                problems.append(f"line {n}: {s} is judged twice, differently")
            else:
                given[s] = (v, reason)
        if problems:
            sys.exit("\n".join(problems) + f"\nnothing written: {len(problems)} line(s) wrong")
        if not given:
            sys.exit("no `<s2><TAB>yes|no|maybe<TAB><reason>` lines on stdin; nothing written")
        written, replaced = write_verdicts(lines, rows, given)
        if written:
            f.seek(0)
            f.write("\n".join(lines) + "\n")
            f.truncate()
    counts = {x: sum(1 for v, _ in given.values() if v == x) for x in VERDICTS}
    now = verdicts("\n".join(lines)).values()
    final = [v for v, _ in now]
    open_ = sum(1 for v, r in now if not judged(v, r))
    print(
        f"{path.relative_to(ROOT)}: {len(given)} verdict(s) read ({', '.join(f'{x} {k}' for x, k in counts.items())}); "
        f"{written} row(s) written, of which {replaced} replaced an earlier verdict; {len(given) - written} unchanged"
    )
    print(
        f"still unjudged: {open_} of {len(final)} candidate(s)"
        + (f", including {final.count('maybe')} `maybe`: resolve each to yes or no" if "maybe" in final else "")
    )
    return 0
