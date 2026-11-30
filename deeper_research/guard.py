"""The pass's guards: Claude Code hooks that refuse a call the spec forbids, and log every refusal.

Run by Claude Code, from `.claude/settings.json`, never by hand. Each reads the hook's JSON on stdin:

  uv run python -m deeper_research.guard pretool   PreToolUse: refuses a call, saying what to use instead
  uv run python -m deeper_research.guard stop      SubagentStop, for `survey-screen`: sends the agent back to work
                                                   while a row in its range is unjudged

The guards hold for every agent of a pipeline type (`survey-pass`, `survey-screen`, `survey-edit`), and for the main
session and its other agents when `DEEPER_RESEARCH_PASS` is set, as `.audits/runner.sh` sets it. A development session
in the repo is not guarded. What `pretool` refuses:

- a write outside the repository, by a file tool or by the shell (a redirect, `tee`, `cp`, `mv`, `rm` and the like);
- a write in `graphs/`, which only the scripts write, except a verifying agent's files in `graphs/<topic>/evidence/`
  (`docs/formats.md`, "graphs/<topic>/");
- a program of the agent's own, saved or inline: `python -c`, Python from stdin or from a script file, `awk`, `perl`
  and the like, `sed -i`, a script run by a shell or by its path. `python -m` runs the repo's modules, and passes;
- a shell read of a pipeline file (`cat`, `head`, `tail`, `sed` and the like on `inputs/`, `surveys/`, `outputs/`,
  `bib/` or `graphs/`), which the Read tool does whole and unaltered;
- a Read or Grep of a JSON file in `graphs/`, or of `graph.html`: `jq` reads one field;
- for `survey-screen`, any shell command but `grep`, `cd`, and `printf` piped to the sheet's `judge`; and any search
  of `graphs/` but of a screening sheet;
- a dispatch of any agent but the pipeline's own (the user's decision, 2026-11-25).

`stop` finds the agent's sheet and range in its brief's `Scope:` line (`docs/dispatch.md`, "Screening"), and blocks
the stop while a row in the range is not judged by the test of `deeper_research/screen.py`, at most three times.

Every refusal is appended, as one JSON line, to `.claude/guard.jsonl` (or the file `DEEPER_RESEARCH_GUARD_LOG`
names), which `.audits/runner.sh collect` gathers: each is the record of a rule an agent tried to break. A guard that
fails on an error of its own lets the call through, and logs the error.
"""

import json
import os
import re
import shlex
import sys
import tempfile
import traceback
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(os.path.realpath(Path(__file__).resolve().parents[1]))
PIPELINE_AGENTS = ("survey-pass", "survey-screen", "survey-edit")
DATA_DIRS = ("inputs", "surveys", "outputs", "bib", "graphs")
SCREEN_STOP_TRIES = 3

INTERPRETERS = {"awk", "gawk", "mawk", "nawk", "perl", "ruby", "node", "nodejs", "deno", "bun", "php", "lua", "Rscript"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
READERS = {
    "cat", "head", "tail", "less", "more", "nl", "bat", "batcat", "tac", "sed", "strings", "od", "xxd", "hexdump",
    "vi", "vim", "view", "nano", "emacs",
}  # fmt: skip
GREPS = {"grep", "egrep", "fgrep", "rg"}
WRITE_ALL = {"rm", "rmdir", "unlink", "shred", "truncate", "touch", "mkdir", "chmod", "chown", "tee", "patch", "mv"}
WRITE_LAST = {"cp", "install", "rsync", "ln"}
DEVICES = ("/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty", "/dev/fd/")
PYTHON = re.compile(r"python(\d+(\.\d+)*)?")
# flags that take a value, by wrapper: the value is not the wrapped command
WRAPPER_FLAGS = {
    "env": {"-u", "--unset", "-C", "--chdir", "-S", "--split-string"},
    "sudo": {"-u", "-g", "-C", "-D", "-h", "-p", "-U"},
    "nice": {"-n", "--adjustment"},
    "timeout": {"-s", "--signal", "-k", "--kill-after"},
    "xargs": {"-I", "-i", "-n", "-P", "-d", "-L", "-s", "-E", "-a", "--arg-file", "--delimiter", "--max-args"},
    "stdbuf": set(),
    "nohup": set(),
    "command": set(),
    "exec": {"-a"},
    "builtin": set(),
    "time": set(),
}
UV_RUN_FLAGS = {
    "--with", "--with-editable", "--with-requirements", "--project", "--directory", "--python", "-p", "--env-file",
    "--extra", "--group", "--only-group", "--no-group", "--package", "--index", "--index-url", "--extra-index-url",
    "--config-file", "--cache-dir",
}  # fmt: skip
READ_JSON = (
    "`{}` is never read whole, nor searched: it is mostly embeddings and numbers. Use `jq` for one field "
    '(docs/formats.md, "graphs/<topic>/")'
)
SCREEN_SEARCH = (
    "a screening agent searches its sheet, the docs and the input, and no other file in graphs/; a search of `{}` "
    "reaches them. Name the file you search, and judge from the sheet alone"
)
# shell words that open or close a block: the command, if any, follows them
RESERVED = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}"}
NO_COMMAND = {"for", "case", "select", "function", "done", "fi", "esac", "in"}
MODULES = {"deeper_research", "pytest", "mdformat", "pre_commit"}
GREP_VALUE_FLAGS = {
    "-e", "--regexp", "-f", "--file", "-m", "--max-count", "-A", "-B", "-C", "--after-context", "--before-context",
    "--context", "-g", "--glob", "-t", "--type", "-T", "--type-not", "-d", "-D", "--label", "-M", "--max-columns",
}  # fmt: skip
HEREDOC = re.compile(r"(?<!<)<<(-?)(?!<)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")


class Refused(Exception):
    """A call the guard refuses: `rule` names the rule, `reason` is what the agent reads."""

    def __init__(self, rule: str, reason: str) -> None:
        """Refuse by `rule`, telling the agent `reason`."""
        super().__init__(reason)
        self.rule, self.reason = rule, reason


@dataclass
class Command:
    """One simple shell command: its words, the files it redirects to and from, and whether stdin is a here-doc."""

    words: list[str]
    writes: list[str] = field(default_factory=list)
    reads: list[str] = field(default_factory=list)
    heredoc: bool = False


# --- paths


def resolve(word: str, cwd: Path) -> Path | None:
    """`word` as an absolute path from `cwd`, with `~` and variables expanded; None if a variable is left."""
    w = os.path.expandvars(os.path.expanduser(word))
    if w.startswith(DEVICES):
        return Path(w)  # not through realpath, which turns /dev/stderr into the pipe or tty behind it
    if "$" in w or "`" in w:
        return None
    p = Path(w) if os.path.isabs(w) else cwd / w
    return Path(os.path.realpath(p))


def in_repo(p: Path) -> bool:
    """Whether `p` is the repository or inside it."""
    return p == ROOT or ROOT in p.parents


def parts(p: Path) -> tuple[str, ...]:
    """`p`'s parts below the repository root; empty outside it."""
    return p.relative_to(ROOT).parts if in_repo(p) and p != ROOT else ()


def is_data(p: Path) -> bool:
    """Whether `p` is in one of the pipeline's data folders, or is one."""
    return bool(parts(p)) and parts(p)[0] in DATA_DIRS


def is_graphs(p: Path) -> bool:
    """Whether `p` is in `graphs/`, or is it."""
    return bool(parts(p)) and parts(p)[0] == "graphs"


def is_evidence(p: Path) -> bool:
    """Whether `p` is a topic's `graphs/<topic>/evidence/`, or in it: a verifying agent writes there."""
    q = parts(p)
    return len(q) >= 3 and q[0] == "graphs" and q[2] == "evidence"


def is_whole_only(p: Path) -> bool:
    """Whether `p` is a file in `graphs/` that is never read whole: a JSON file, or `graph.html`."""
    return is_graphs(p) and (p.suffix == ".json" or p.name == "graph.html")


def is_sheet(p: Path) -> bool:
    """Whether `p` is a screening sheet."""
    q = parts(p)
    return len(q) == 3 and q[0] == "graphs" and q[2] in ("expand-screen.md", "fringe-screen.md")


def reaches_whole_only(p: Path) -> bool:
    """Whether a search of `p` reaches a JSON file in `graphs/`: it is one, or a folder that holds them."""
    return is_whole_only(p) or p == ROOT or p in ROOT.parents or (is_graphs(p) and len(parts(p)) <= 2)


def reaches_graphs(p: Path) -> bool:
    """Whether a search of `p` reaches a file in `graphs/` other than a screening sheet."""
    return p == ROOT or p in ROOT.parents or (is_graphs(p) and not is_sheet(p))


def show(p: Path) -> str:
    """`p` as the agent would write it: relative to the repository when inside it."""
    return "/".join(parts(p)) or "." if in_repo(p) else str(p)


def check_write(p: Path | None, word: str, how: str) -> None:
    """Refuse a write to `p` (written by the agent as `word`) by `how`, if the spec forbids it."""
    if p is None:
        raise Refused("write-unresolved", f"{how} writes to `{word}`, a path the guard cannot resolve; name the path")
    if str(p).startswith(DEVICES):
        return
    if not in_repo(p):
        raise Refused(
            "write-outside-repo",
            f"{how} writes to `{p}`, outside the repository: write no file but those your brief names, inside "
            "the repo. Keep a printout in your context, or in the survey where the spec puts it",
        )
    if is_graphs(p) and not is_evidence(p):
        raise Refused(
            "write-graphs",
            f'{how} writes to `{show(p)}`: only the scripts write in graphs/ (docs/formats.md, "graphs/<topic>/"). '
            "Use the script that writes it, such as the sheet's `judge` or `deeper_research/assign.py reject`",
        )


# --- the shell


def strip_heredocs(cmd: str) -> tuple[str, bool]:
    """`cmd` without its here-documents' bodies, and whether it had any."""
    lines, out, i, found = cmd.split("\n"), [], 0, False
    while i < len(lines):
        out.append(lines[i])
        line, i = lines[i], i + 1
        for m in HEREDOC.finditer(line):
            found = True
            dash, delim = m.group(1) == "-", m.group(3)
            while i < len(lines) and (lines[i].lstrip("\t") if dash else lines[i]) != delim:
                i += 1
            i += 1
    return "\n".join(out), found


# One branch per state of a small quote scanner; split, it would be harder to follow.
def substitutions(cmd: str) -> Iterator[str]:  # noqa: C901
    """The commands inside `$(...)` and backticks, outside single quotes and here-documents' bodies."""
    text, _ = strip_heredocs(cmd)
    single = double = False
    i = 0
    while i < len(text):
        ch = text[i]
        if single:
            single = ch != "'"
        elif ch == "\\":
            i += 1
        elif ch == "'" and not double:
            single = True
        elif ch == '"':
            double = not double
        elif text.startswith("$(", i):
            depth, j = 0, i + 1
            while j < len(text):
                depth += {"(": 1, ")": -1}.get(text[j], 0)
                if depth == 0:
                    break
                j += 1
            yield text[i + 2 : j]
            i = j
        elif ch == "`":
            j = text.find("`", i + 1)
            if j < 0:
                break
            yield text[i + 1 : j]
            i = j
        i += 1


def is_op(token: str) -> bool:
    """Whether a token is a shell operator (a quoted word of operator characters reads as one too)."""
    return bool(token) and all(c in ";&|<>()\n" for c in token)


def commands(cmd: str) -> list[Command]:
    """The simple commands of a shell command line, in order. Raises ValueError if it does not parse."""
    text, heredoc = strip_heredocs(cmd)
    text = text.replace("\\\n", " ")  # a line continued by a backslash is one line
    lex = shlex.shlex(text, posix=True, punctuation_chars=";&|<>()\n")
    lex.whitespace_split, lex.whitespace, lex.commenters = True, " \t\r", ""
    tokens = list(lex)
    out, cur, i = [], Command([]), 0
    while i < len(tokens):
        t = tokens[i]
        nxt = tokens[i + 1] if i + 1 < len(tokens) and not is_op(tokens[i + 1]) else None
        if not is_op(t):
            if not (t.isdigit() and i + 1 < len(tokens) and is_op(tokens[i + 1]) and ">" in tokens[i + 1]):
                cur.words.append(t)
        elif ">" in t:
            if nxt is not None and not (t.endswith("&") and (nxt.isdigit() or nxt == "-")):
                cur.writes.append(nxt)
            i += nxt is not None
        elif "<" in t:
            cur.heredoc |= t.startswith("<<") and heredoc
            if nxt is not None and not t.startswith("<<"):
                cur.reads.append(nxt)
            i += nxt is not None
        else:
            if cur.words or cur.writes:
                out.append(cur)
            cur = Command([])
        i += 1
    if cur.words or cur.writes:
        out.append(cur)
    return out


# One branch per kind of wrapper, each a few lines: splitting them would scatter one table across functions.
def unwrap(words: list[str]) -> list[str]:  # noqa: C901
    """The command a wrapper runs (`env X=1`, `timeout 5`, `xargs`, `uv run`, `rtk` ...), with its arguments."""
    w = list(words)
    while w:
        while w and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", w[0]):
            w = w[1:]
        if not w:
            return w
        name = os.path.basename(w[0])
        if name in NO_COMMAND:
            return []
        if name in RESERVED:
            w = w[1:]
        elif name in WRAPPER_FLAGS:
            i = 1
            while i < len(w) and (w[i].startswith("-") or (name == "env" and "=" in w[i])):
                i += 2 if w[i] in WRAPPER_FLAGS[name] else 1
            if name == "timeout" and i < len(w):
                i += 1  # the duration
            w = w[i:]
        elif name == "rtk" and len(w) > 1:
            w = (["cat"] + w[2:]) if w[1] == "read" else w[2:] if w[1] == "proxy" else w[1:]
        elif name == "uv" and len(w) > 1 and w[1] == "run":
            i = 2
            while i < len(w) and w[i].startswith("-"):
                if w[i] in ("-m", "--module"):
                    return ["python", *w[i:]]
                if w[i] in ("-s", "--script"):
                    return ["python", *w[i + 1 :]]
                i += 2 if w[i] in UV_RUN_FLAGS else 1
            w = w[i:]
        else:
            return w
    return w


def foreign_module(mod: str) -> str | None:
    """What makes `python -m <mod>` a program not the repo's, or None for the repo's modules and its dev tools."""
    return None if mod.split(".", maxsplit=1)[0] in MODULES else f"a module that is not the repo's (`python -m {mod}`)"


def python_program(args: list[str], heredoc: bool) -> str | None:
    """What makes a Python call the agent's own program (`-c`, stdin, a script file), or None for `python -m`."""
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-":
            return "a program on stdin"
        if a.startswith("--"):
            i += 1
            continue
        if a.startswith("-"):
            letters = a[1:]
            for k, c in enumerate(letters):
                if c == "m":
                    return foreign_module(letters[k + 1 :] or (args[i + 1] if i + 1 < len(args) else ""))
                if c == "c":
                    return "an inline program (`-c`)"
                if c in "XW" and k == len(letters) - 1:
                    i += 1
            i += 1
            continue
        if Path(a).parts[:1] == ("deeper_research",) or a.startswith(str(ROOT / "deeper_research")):
            return None
        return f"a script of its own (`{a}`)"
    return "a program on stdin" if heredoc or not args else None


def sed_in_place(args: list[str]) -> bool:
    """Whether `sed`'s arguments edit a file in place."""
    for a in args:
        if a.startswith("--in-place"):
            return True
        if a.startswith("-") and not a.startswith("--") and "i" in a[1:].split("e")[0]:
            return True
    return False


def interpreted(base: str, args: list[str], c: Command) -> str | None:
    """What makes a call to an interpreter, or to `sed`, a program of the agent's own; None if nothing does."""
    if PYTHON.fullmatch(base):
        return python_program(args, c.heredoc)
    if base in INTERPRETERS:
        return f"an inline program (`{base}`)"
    if base == "sed" and sed_in_place(args):
        return "an in-place edit (`sed -i`)"
    return None


def script(name: str, args: list[str], c: Command, cwd: Path) -> str | None:
    """What makes a command a script of the agent's own, run by a shell or by its path; None if nothing does."""
    base = os.path.basename(name)
    if base in ("source", ".") and args and args[0].endswith("bin/activate"):
        return None
    if base.endswith((".py", ".sh")) or base in ("source", "."):
        return f"a script of its own (`{' '.join([name, *args[:1]])}`)"
    if base in SHELLS and not any(a.startswith("-") and "c" in a for a in args):
        if args:
            return f"a script of its own (`{base} {args[0]}`)"
        return "a program on stdin" if c.heredoc else None
    if "/" in name:
        p = resolve(name, cwd)
        if p is None or in_repo(p) or str(p).startswith(tempfile.gettempdir()):
            return f"a script of its own (`{name}`)"
    return None


def own_program(name: str, args: list[str], c: Command, cwd: Path) -> None:
    """Refuse a program of the agent's own: inline, from stdin, or saved."""
    what = interpreted(os.path.basename(name), args, c) or script(name, args, c, cwd)
    if what:
        raise Refused(
            "own-program",
            f"this runs {what}. Use the repo's scripts in deeper_research/ and the tools in your tool list, and "
            "nothing else: no program of your own, saved or inline. If the job needs a tool the repo lacks, stop "
            "that part and report what you needed and why",
        )


def check_reads(base: str, args: list[str], c: Command, cwd: Path) -> None:
    """Refuse a shell read of a pipeline file: by a command that prints files, or by an input redirect."""
    words = [a for a in args if not a.startswith("-")] if base in READERS else []
    for a in words + c.reads:
        # a path with a variable left in it is judged by its literal part, such as `graphs/topic/` of `graphs/topic/$id`
        p = resolve(a, cwd) if "$" not in a else resolve(a.split("$")[0], cwd) if a.split("$")[0] else None
        if p is not None and is_data(p):
            tail = "; for a JSON file in graphs/, `jq` for one field" if is_whole_only(p) else ""
            raise Refused(
                "shell-read",
                f"`{base or '<'}` reads `{show(p)}`, a pipeline file. Read it with the Read tool, which shows it "
                f"whole and unaltered, with offset and limit for a part{tail}",
            )


def grep_paths(base: str, args: list[str], cwd: Path) -> tuple[list[Path], bool, bool]:
    """The paths a grep or rg searches; whether it is recursive; whether it filters files by name or type."""
    positional: list[str] = []
    pattern_given, recursive, filtered, i = False, base == "rg", False, 0
    while i < len(args):
        a = args[i]
        pattern_given |= a in ("-e", "--regexp", "-f", "--file")
        filtered |= a.startswith(("--include", "-g", "--glob", "-t", "--type"))
        if a in GREP_VALUE_FLAGS:
            i += 2
            continue
        if a.startswith("--"):
            recursive |= a in ("--recursive", "--dereference-recursive")
        elif a.startswith("-") and len(a) > 1:
            recursive |= base != "rg" and ("r" in a[1:] or "R" in a[1:])
        else:
            positional.append(a)
        i += 1
    if not pattern_given:
        positional = positional[1:]
    paths = [p for a in positional if (p := resolve(a, cwd)) is not None]
    return paths or ([cwd] if recursive else []), recursive, filtered


def check_search(base: str, args: list[str], cwd: Path, screen: bool) -> None:
    """Refuse a shell search of what is never read whole, or, for `survey-screen`, of graphs/ beyond its sheet."""
    if base == "jq":
        files = [a for a in args if not a.startswith("-")]
        if (
            files
            and files[0].strip() in (".", "")
            and any((p := resolve(a, cwd)) is not None and is_whole_only(p) for a in files[1:])
        ):
            raise Refused("read-json", READ_JSON.format(" ".join(files[1:])))
        return
    if base not in GREPS:
        return
    paths, recursive, filtered = grep_paths(base, args, cwd)
    for p in paths:
        if screen and reaches_graphs(p):
            raise Refused("screen-search", SCREEN_SEARCH.format(show(p)))
        if is_whole_only(p) or (recursive and not filtered and reaches_whole_only(p)):
            raise Refused(
                "read-json",
                READ_JSON.format(show(p)) + "; to search the repo, name the folders, or add `--include='*.md'`",
            )


def check_writes(base: str, args: list[str], c: Command, cwd: Path) -> None:
    """Refuse a shell write the spec forbids: by redirection, or by a command that writes its file arguments."""
    for word in c.writes:
        check_write(resolve(word, cwd), word, f"the redirect `> {word}`")
    files = [a for a in args if not a.startswith("-")]
    targets = files if base in WRITE_ALL else files[-1:] if base in WRITE_LAST and len(files) > 1 else []
    if base == "dd":
        targets = [a[3:] for a in args if a.startswith("of=")]
    if base == "mdformat" or (base == "git" and args[:1] in (["checkout"], ["restore"], ["rm"], ["mv"])):
        targets = files[1:] if base == "git" else files
    if base in ("curl", "wget"):
        targets = [args[k + 1] for k, a in enumerate(args[:-1]) if a in ("-o", "--output", "-O", "--output-document")]
        targets = [t for t in targets if not t.startswith(("-", "http"))]
        if base == "wget" and not targets:
            targets = ["."]
        elif base == "curl" and ("-O" in args or "--remote-name" in args):
            targets.append(".")
    if base == "find" and "-delete" in args:
        targets = args[: next((k for k, a in enumerate(args) if a[:1] in "-(!"), len(args))]
    for word in targets:
        check_write(resolve(word, cwd), word, f"`{base}`")


def screen_command(base: str, words: list[str], c: Command, cwd: Path) -> None:
    """For `survey-screen`: refuse any command but grep, cd, printf and the sheet's judge."""
    judge = re.fullmatch(
        r"python -m deeper_research\.(expand|fringe) (judge|verdicts) \S+", " ".join(["python", *words[1:]])
    )
    ok = base in GREPS or base in ("cd", "printf") or (PYTHON.fullmatch(base) is not None and judge is not None)
    if c.writes and any(not resolve(w, cwd) or not str(resolve(w, cwd)).startswith(DEVICES) for w in c.writes):
        ok = False
    if not ok:
        raise Refused(
            "screen-shell",
            f"a screening agent runs only `grep`, and the sheet's `judge` fed by `printf` "
            "(`printf '<s2>\\tyes\\t<reason>\\n' | uv run python -m deeper_research.expand judge <topic>`, or "
            f"`fringe` for the fringe sheet); `{' '.join(words[:3])}` is neither. Read the sheet with the Read tool",
        )


def inner_commands(base: str, args: list[str]) -> Iterator[str]:
    """The command lines a command runs in turn: `bash -c`'s, `eval`'s, `find -exec`'s."""
    if base in SHELLS:
        flag = next((k for k, a in enumerate(args) if a.startswith("-") and "c" in a), None)
        if flag is not None and flag + 1 < len(args):
            yield args[flag + 1]
    elif base == "eval":
        yield " ".join(args)
    elif base == "find":
        for k, a in enumerate(args):
            if a in ("-exec", "-execdir", "-ok", "-okdir"):
                end = next((j for j in range(k + 1, len(args)) if args[j] in (";", "+")), len(args))
                yield shlex.join(args[k + 1 : end])


def parse(command: str, screen: bool) -> list[Command]:
    """The simple commands of `command`. One that does not parse is refused for `survey-screen`; bash refuses it too."""
    try:
        return commands(command)
    except ValueError as e:
        if screen:
            raise Refused("screen-shell", f"the guard cannot parse this command ({e}); write it plainly") from e
        return []


def with_loops(words: list[str], loops: dict[str, list[str]]) -> list[str]:
    """`words`, each naming a `for` loop's variable taken once for every word the loop runs over."""
    out = []
    for w in words:
        m = re.search(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", w)
        out += [w.replace(m.group(0), v) for v in loops[m.group(1)]] if m and m.group(1) in loops else [w]
    return out


def check_bash(command: str, cwd: Path, screen: bool, depth: int = 0) -> None:
    """Refuse a shell command line, or any command inside it, that the spec forbids."""
    nested = depth < 3
    loops: dict[str, list[str]] = {}
    for c in parse(command, screen):
        if len(c.words) > 2 and c.words[0] == "for" and c.words[2] == "in":
            loops[c.words[1]] = c.words[3:]
        c.words, c.writes, c.reads = (with_loops(x, loops) for x in (c.words, c.writes, c.reads))
        words = unwrap(c.words) or [""]
        name, args = words[0], words[1:]
        base = os.path.basename(name)
        if screen and name:
            screen_command(base, words, c, cwd)
        for inner in inner_commands(base, args) if nested else ():
            check_bash(inner, cwd, screen, depth + 1)
        if name:
            own_program(name, args, c, cwd)
        check_reads(base, args, c, cwd)
        check_search(base, args, cwd, screen)
        check_writes(base, args, c, cwd)
        if base == "cd":
            cwd = (resolve(args[0], cwd) if args else Path.home()) or cwd
    for inner in substitutions(command) if nested else ():
        check_bash(inner, cwd, screen, depth + 1)


# --- the hooks


def guarded(event: dict[str, Any]) -> bool:
    """Whether the call is a pass's: by a pipeline agent, or in a session started for a pass."""
    return event.get("agent_type") in PIPELINE_AGENTS or bool(os.environ.get("DEEPER_RESEARCH_PASS"))


def pretool(event: dict[str, Any]) -> None:
    """Raise Refused if the tool call in `event` breaks a rule the guard enforces."""
    if not guarded(event):
        return
    tool, inp = event.get("tool_name", ""), event.get("tool_input") or {}
    screen = event.get("agent_type") == "survey-screen"
    cwd = Path(os.path.realpath(event.get("cwd") or ROOT))
    if tool in ("Agent", "Task") and inp.get("subagent_type") not in PIPELINE_AGENTS:
        raise Refused(
            "agent-type",
            f"a pass dispatches only its own agents, {', '.join(f'`{a}`' for a in PIPELINE_AGENTS)}, each for a brief "
            f"in docs/dispatch.md, not `{inp.get('subagent_type') or 'the default agent'}`. Waiting on an agent needs "
            "no dispatch: its notification arrives by itself",
        )
    if tool == "Bash":
        check_bash(str(inp.get("command", "")), cwd, screen)
    elif tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        word = str(inp.get("file_path") or inp.get("notebook_path") or "")
        check_write(resolve(word, cwd), word, f"`{tool}`")
    elif tool in ("Read", "Grep", "Glob") and (inp.get("file_path") or inp.get("path")):
        p = resolve(str(inp.get("file_path") or inp.get("path")), cwd)
        if p is not None and is_whole_only(p) and tool != "Glob":
            raise Refused("read-json", READ_JSON.format(show(p)))
    if screen and tool == "Grep":
        p = resolve(str(inp.get("path") or cwd), cwd)
        if p is not None and reaches_graphs(p):
            raise Refused("screen-search", SCREEN_SEARCH.format(show(p)))


def log_path() -> Path:
    """The refusal log: `DEEPER_RESEARCH_GUARD_LOG`, or `.claude/guard.jsonl` in the repository."""
    return Path(os.environ.get("DEEPER_RESEARCH_GUARD_LOG") or ROOT / ".claude" / "guard.jsonl")


def log(event: dict[str, Any], rule: str, reason: str, **extra: object) -> None:
    """Append one refusal, or one error of the guard's own, to the log."""
    inp = event.get("tool_input") or {}
    entry = {
        "time": datetime.now(UTC).isoformat(timespec="seconds"),
        "hook": event.get("hook_event_name"),
        "session": event.get("session_id"),
        "agent_type": event.get("agent_type") or "main",
        "agent_id": event.get("agent_id"),
        "tool": event.get("tool_name"),
        "input": inp.get("command")
        or inp.get("file_path")
        or inp.get("path")
        or inp.get("notebook_path")
        or (f"subagent_type={inp.get('subagent_type')}" if event.get("tool_name") in ("Agent", "Task") else None),
        "rule": rule,
        "reason": reason,
        **extra,
    }
    path = log_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as e:  # the decision stands; the lost entry is said where Claude Code shows a hook's stderr
        print(f"deeper_research.guard: could not write {path}: {e}; lost: {json.dumps(entry)}", file=sys.stderr)


def brief(transcript: str | None) -> str:
    """The text of the first user message in a subagent's transcript: its brief."""
    if not transcript or not Path(transcript).exists():
        return ""
    with open(transcript) as f:
        for line in f:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec.get("type") != "user":
                continue
            content = (rec.get("message") or {}).get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "\n".join(str(b.get("text", "")) for b in content if isinstance(b, dict))
    return ""


def screen_range(text: str) -> tuple[str, int, int] | None:
    """(sheet path, first row, last row) from a Screening brief's `Scope:` line, or None if it gives none."""
    scope = next((ln for ln in text.splitlines() if ln.strip().startswith("Scope:")), "")
    for src in (scope, text):
        sheet = re.search(r"graphs/[A-Za-z0-9._-]+/(?:expand|fringe)-screen\.md", src)
        rows = re.search(r"rows?\s+(\d+)(?:\s*(?:-|–|—|to)\s*(\d+))?", src)
        if sheet and rows:
            return sheet.group(0), int(rows.group(1)), int(rows.group(2) or rows.group(1))
    return None


def stop(event: dict[str, Any]) -> str | None:
    """For a `survey-screen` agent about to stop: why it must go on, or None if it may stop."""
    # Imported here, so that `pretool`, which runs on every tool call, starts without it.
    from deeper_research.screen import judged, sheet_rows  # noqa: PLC0415

    if event.get("agent_type") != "survey-screen":
        return None
    if str(event.get("last_assistant_message") or "").lstrip().startswith("STOP:"):
        return None
    found = screen_range(brief(event.get("agent_transcript_path")))
    if found is None:
        log(event, "screen-range-unknown", "no sheet and row range in the brief's Scope line; the stop is not checked")
        return None
    sheet, first, last = found
    path = ROOT / sheet
    if not path.exists():
        log(event, "screen-range-unknown", f"{sheet} does not exist; the stop is not checked")
        return None
    open_rows = []
    for _, h, cells in sheet_rows(path.read_text()):
        n = int(cells[h.index("#")]) if "#" in h and cells[h.index("#")].isdigit() else 0
        verdict, reason = cells[h.index("in scope")].strip().lower(), cells[h.index("reason")].strip()
        if first <= n <= last and not judged(verdict, reason):
            open_rows.append(n)
    if not open_rows:
        return None
    tries = sum(
        1
        for e in read_log()
        if e.get("agent_id") == event.get("agent_id") and e.get("rule") == "screen-unjudged" and e.get("agent_id")
    )
    shown = ", ".join(map(str, open_rows[:20])) + (", ..." if len(open_rows) > 20 else "")
    reason = (
        f"Rows {shown} ({len(open_rows)} of your range {first}-{last} on {sheet}) are not judged: each needs `yes` "
        "or `no`, not `maybe`, with a reason of at least two words, recorded through the sheet's `judge`. Judge "
        "them before you stop. If you cannot, make the first line of your report `STOP: <id> — <the reason>`."
    )
    if tries >= SCREEN_STOP_TRIES:
        log(event, "screen-unjudged-gave-up", reason, rows=open_rows)
        return None
    log(event, "screen-unjudged", reason, rows=open_rows)
    return reason


def read_log() -> Iterator[dict[str, Any]]:
    """The entries of the refusal log, if it exists."""
    path = log_path()
    if not path.exists():
        return
    with open(path) as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def main(argv: list[str] | None = None) -> int:
    """Run one hook, `pretool` or `stop`, on the event JSON on stdin; print Claude Code's decision, if any."""
    args = sys.argv[1:] if argv is None else argv
    if args not in (["pretool"], ["stop"]):
        sys.exit("usage: python -m deeper_research.guard pretool|stop  (run by Claude Code's hooks)")
    event: dict[str, Any] = {}
    try:
        loaded = json.load(sys.stdin)
        if not isinstance(loaded, dict):
            raise TypeError(f"the hook's input is a JSON {type(loaded).__name__}, not an object")
        event = loaded
        if args == ["pretool"]:
            pretool(event)
        else:
            reason = stop(event)
            if reason:
                print(json.dumps({"decision": "block", "reason": reason}))
    except Refused as r:
        decision = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"{r.reason}. (Refused by the pass's guard, deeper_research/guard.py; "
            "every refusal is logged for the audit.)",
        }
        print(json.dumps({"hookSpecificOutput": decision}), flush=True)
        log(event, r.rule, r.reason)
    # A guard's own error must not stop a pass: the call goes through, and the error is logged.
    except Exception as e:  # noqa: BLE001
        log(event, "guard-error", f"{type(e).__name__}: {e}", trace=traceback.format_exc())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
