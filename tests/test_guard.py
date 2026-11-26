"""The pass's guards, `deeper_research/guard.py`: what they refuse, what they let through, and the log."""

import io
import json
import tempfile
from pathlib import Path
from typing import Any

import pytest

from deeper_research import guard

T = "graphs/topic"
SHEET_HEAD = "| # | s2 | title | abstract | in scope | reason |\n| -- | -- | -- | -- | -- | -- |\n"


@pytest.fixture(autouse=True)
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository root of its own, with an empty refusal log, and no pass session set."""
    root = tmp_path / "repo"
    (root / T).mkdir(parents=True)
    monkeypatch.setattr(guard, "ROOT", root.resolve())
    monkeypatch.setenv("DEEPER_RESEARCH_GUARD_LOG", str(tmp_path / "guard.jsonl"))
    monkeypatch.delenv("DEEPER_RESEARCH_PASS", raising=False)
    return root.resolve()


def bash(command: str, agent: str | None = "survey-pass", cwd: Path | None = None) -> str | None:
    """The rule that refuses `command` from `agent`, or None if it passes."""
    event: dict[str, Any] = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd or guard.ROOT)}
    if agent:
        event["agent_type"] = agent
    try:
        guard.pretool(event)
    except guard.Refused as r:
        return r.rule
    return None


def tool(name: str, agent: str = "survey-pass", **inp: str) -> str | None:
    """The rule that refuses a file tool's call, or None if it passes."""
    try:
        guard.pretool({"tool_name": name, "tool_input": inp, "agent_type": agent, "cwd": str(guard.ROOT)})
    except guard.Refused as r:
        return r.rule
    return None


@pytest.mark.parametrize(
    ("command", "rule"),
    [
        # what the spec runs
        ("uv run python -m deeper_research.check topic --gate G1", None),
        ("uv run --quiet python -m deeper_research.assign add topic 2401.00001", None),
        ("cd /x && uv run python -m deeper_research.pool topic 2>&1 | tail -20", None),
        ("jq '.papers[\"2504.13837\"] | {date, citations}' graphs/topic/pool.json", None),
        ("grep -n '^| 101 |' graphs/topic/expand-screen.md", None),
        ("ls graphs/topic && wc -l graphs/topic/rejected.md", None),
        ("uv run python -m deeper_research.check topic > /dev/null", None),
        ("git status --short", None),
        # inline and saved programs (E17, E31)
        ("python3 -I -c 'import json; print(1)'", "own-program"),
        ("python3 -Ic 'print(1)'", "own-program"),
        ("uv run python -c 'print(1)'", "own-program"),
        ("python3 - <<'EOF'\nimport json\nprint(json.load(open('graphs/topic/expand.json')))\nEOF", "own-program"),
        ("python3 <<EOF\nprint(1)\nEOF", "own-program"),
        ("cat x.txt | python3", "own-program"),
        ("python3 /tmp/count.py", "own-program"),
        ("uv run count.py", "own-program"),
        ("awk -F'|' '{print $3}' graphs/topic/expand-screen.md", "own-program"),
        ("ls | awk '{print $1}'", "own-program"),
        ("perl -ne 'print' x", "own-program"),
        ("sed -i 's/a/b/' surveys/topic.md", "own-program"),
        ("sed -i.bak 's/a/b/' notes.txt", "own-program"),
        ("bash /tmp/run.sh", "own-program"),
        ("./run.sh", "own-program"),
        ("bash -c 'python3 -c 1'", "own-program"),
        ("echo \"$(python3 -c 'print(1)')\"", "own-program"),
        ("find graphs -name '*.md' -exec awk 1 {} \\;", "own-program"),
        ("timeout 60 env X=1 python3 -c 1", "own-program"),
        # writes outside the repo (E31) and in graphs/ (E16, E19)
        ("uv run python -m deeper_research.check topic > /tmp/out.txt", "write-outside-repo"),
        ("grep x surveys/topic.md | tee /tmp/claude-1000/line.txt", "write-outside-repo"),
        ("cp surveys/topic.md ~/backup.md", "write-outside-repo"),
        ("cd /tmp && echo x > notes.txt", "write-outside-repo"),
        ("echo x >> graphs/topic/rejected.md", "write-graphs"),
        ("rm graphs/topic/expand.json", "write-graphs"),
        ("mv graphs/topic/expand-screen.md old.md", "write-graphs"),
        ("echo x > $UNSET_VARIABLE_FOR_THE_GUARD/x", "write-unresolved"),
        # shell reads of pipeline files
        ("cat surveys/topic.md", "shell-read"),
        ("head -50 graphs/topic/expand-screen.md", "shell-read"),
        ("sed -n '1,20p' inputs/topic.md", "shell-read"),
        ("rtk read graphs/topic/rejected.md", "shell-read"),
        ("cat docs/process.md", None),
        # found by the review of 2026-11-12
        ("for f in surveys/*.md; do cat $f; done", "shell-read"),
        ("for f in a b; do python3 -c 'print(1)'; done", "own-program"),
        ("if true; then rm graphs/topic/pool.json; fi", "write-graphs"),
        ("{ cat surveys/topic.md; }", "shell-read"),
        ("while read id; do cat graphs/topic/$id.md; done < ids.txt", "shell-read"),
        ("head -n 40 < surveys/topic.md", "shell-read"),
        ("echo done > /dev/stderr", None),
        ("uv run python -m deeper_research.check topic 2>/dev/stderr", None),
        (
            "printf 'S1\\tsupported\\tquote in `graphs/topic/evidence/x.md`\\n'"
            " | uv run python -m deeper_research.audit judge topic",
            None,
        ),
        ("git commit -m \"$(cat <<'EOF'\nfix: `deeper_research/expand.py`\nEOF\n)\"", None),
        ("grep 2023 graphs/topic/fringe.json", "read-json"),
        ("jq . graphs/topic/pool.json", "read-json"),
        ("grep -rn 'model collapse' .", "read-json"),
        ("grep -rn --include='*.md' 'model collapse' .", None),
        ("grep -rn 'model collapse' docs surveys", None),
        ("uv run python -m json.tool graphs/topic/pool.json", "own-program"),
        ("python3 -m count_rows", "own-program"),
        ("uv run python -m pytest tests/gates -q", None),
        ("curl -s -o /tmp/x.pdf https://arxiv.org/pdf/2401.00001", "write-outside-repo"),
        ("cd /tmp && wget https://arxiv.org/pdf/2401.00001", "write-outside-repo"),
        ("git checkout -- graphs/topic/expand-screen.md", "write-graphs"),
        ("uv run mdformat graphs/topic/rejected.md", "write-graphs"),
        ("uv run mdformat docs/process.md", None),
        ("mkdir -p graphs/topic/evidence", None),
        ("source .venv/bin/activate", None),
    ],
)
def test_bash(command: str, rule: str | None) -> None:
    """A pass agent's shell command is refused by the rule given, or passes."""
    assert bash(command) == rule


@pytest.mark.parametrize(
    ("command", "rule"),
    [
        ("printf 'abc\\tyes\\tmodel collapse loop\\n' | uv run python -m deeper_research.expand judge topic", None),
        ("printf '%s\\n' x | uv run --quiet python -m deeper_research.fringe judge topic", None),
        ("uv run python -m deeper_research.expand verdicts topic", None),
        ("grep -n '^| 101 |' graphs/topic/expand-screen.md", None),
        ("grep -n -i 'screening for scope' docs/process.md", None),
        ("cd /x && grep -c x graphs/topic/fringe-screen.md", None),
        ("curl -s https://api.semanticscholar.org/graph/v1/paper/x", "screen-shell"),
        ("echo x | uv run python -m deeper_research.expand judge topic", "screen-shell"),
        ("uv run python -m deeper_research.check topic", "screen-shell"),
        ("wc -l graphs/topic/expand-screen.md", "screen-shell"),
        ("grep x graphs/topic/expand-screen.md > notes.txt", "screen-shell"),
        ("grep 2023 graphs/topic/fringe.json", "screen-search"),
        ("grep -rn 'model collapse' .", "screen-search"),
        ("printf 'it's' | x", "screen-shell"),
        # the multi-line printf of docs/tooling.md, "Screening sheets"
        (
            "printf '%s\\t%s\\t%s\\n' \\\n  abc no \"about image classification\" \\\n"
            '  def yes "tests recursive training on generated text" \\\n'
            "  | uv run python -m deeper_research.expand judge topic",
            None,
        ),
        (
            "printf '%s\\t%s\\t%s\\n' abc no 'about `image` classification'"
            " | uv run python -m deeper_research.fringe judge topic",
            None,
        ),
        ("cd graphs/topic && grep -n '^| 101 |' expand-screen.md", None),
        ("grep -c . graphs/topic/expand-screen.md", None),
        ("grep -n graphs docs/dispatch.md", None),
        ("grep -rn year", "screen-search"),
        ("rg year", "screen-search"),
    ],
)
def test_screen_bash(command: str, rule: str | None) -> None:
    """A screening agent runs only grep, and the sheet's judge fed by printf."""
    assert bash(command, "survey-screen") == rule


def test_who_is_guarded(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pipeline agents always; the main session and other agents only in a pass's session."""
    assert bash("python3 -c 1", None) is None
    assert bash("python3 -c 1", "general-purpose") is None
    assert bash("python3 -c 1", "survey-edit") == "own-program"
    monkeypatch.setenv("DEEPER_RESEARCH_PASS", "1")
    assert bash("python3 -c 1", None) == "own-program"
    assert bash("python3 -c 1", "general-purpose") == "own-program"


def test_file_tools(repo: Path) -> None:
    """Write and Edit stay in the repo and out of graphs/, but for evidence; JSON in graphs/ is never read whole."""
    assert tool("Edit", file_path=str(repo / "surveys/topic.md")) is None
    assert tool("Write", file_path=str(repo / T / "evidence/2401.00001.md")) is None
    assert (
        tool("Write", file_path=str(Path(tempfile.gettempdir()) / "claude-1000/expansion-line.txt"))
        == "write-outside-repo"
    )
    assert tool("Edit", file_path=str(repo / T / "rejected.md")) == "write-graphs"
    assert tool("Write", file_path=str(repo / T / "expand-screen.md")) == "write-graphs"
    assert tool("Read", file_path=str(repo / T / "expand-screen.md"), offset="100") is None
    assert tool("Read", file_path=str(repo / T / "pool.json")) == "read-json"
    assert tool("Read", file_path=str(repo / T / "graph.html")) == "read-json"
    assert tool("Grep", path=str(repo / T / "fringe.json"), pattern="2023") == "read-json"
    assert tool("Grep", "survey-screen", path=str(repo / T / "expand-screen.md"), pattern="^| 101 |") is None
    assert tool("Grep", "survey-screen", path=str(repo / "docs"), pattern="Screening") is None
    assert tool("Grep", "survey-screen", pattern="model collapse") == "screen-search"
    assert tool("Grep", "survey-screen", path=str(repo / T), pattern="x") == "screen-search"
    assert tool("Grep", "survey-pass", path=str(repo / T), pattern="x") is None


def test_agent_types(monkeypatch: pytest.MonkeyPatch) -> None:
    """In a pass, only the pipeline's agents are dispatched; a development session dispatches any."""

    def dispatch(subagent_type: str | None, agent: str | None = None) -> str | None:
        inp = {"prompt": "x"} | ({"subagent_type": subagent_type} if subagent_type else {})
        event: dict[str, Any] = {"tool_name": "Agent", "tool_input": inp, "cwd": str(guard.ROOT)}
        if agent:
            event["agent_type"] = agent
        try:
            guard.pretool(event)
        except guard.Refused as r:
            return r.rule
        return None

    assert dispatch("claude") is None
    monkeypatch.setenv("DEEPER_RESEARCH_PASS", "1")
    for ok in guard.PIPELINE_AGENTS:
        assert dispatch(ok) is None
    assert dispatch("claude") == "agent-type"
    assert dispatch("general-purpose") == "agent-type"
    assert dispatch(None) == "agent-type"
    assert dispatch("Explore", "survey-pass") == "agent-type"


def test_agent_type_hook(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """A refused dispatch, by `Agent` or the older `Task`, is denied and logged with the type it asked for."""
    monkeypatch.setenv("DEEPER_RESEARCH_PASS", "1")
    for name in ("Agent", "Task"):
        event = {"hook_event_name": "PreToolUse", "tool_name": name, "tool_input": {"subagent_type": "claude"}}
        out = json.loads(run(["pretool"], event, monkeypatch, capsys))["hookSpecificOutput"]
        assert out["permissionDecision"] == "deny"
        assert "survey-pass" in out["permissionDecisionReason"]
    entries = log_entries()
    assert [(e["rule"], e["tool"], e["input"]) for e in entries] == [
        ("agent-type", "Agent", "subagent_type=claude"),
        ("agent-type", "Task", "subagent_type=claude"),
    ]


def run(
    args: list[str], event: dict[str, Any], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> str:
    """Run the hook `args` on `event` as stdin; its stdout."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(event)))
    assert guard.main(args) == 0
    return capsys.readouterr().out


def log_entries() -> list[dict[str, Any]]:
    """The refusal log's entries."""
    return list(guard.read_log())


def test_hook_output_and_log(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """A refusal is Claude Code's deny decision, and one line in the log; a pass is silent."""
    event = {
        "hook_event_name": "PreToolUse",
        "session_id": "s1",
        "agent_type": "survey-screen",
        "agent_id": "a1",
        "tool_name": "Bash",
        "tool_input": {"command": "curl -s https://example.org"},
        "cwd": str(guard.ROOT),
    }
    out = json.loads(run(["pretool"], event, monkeypatch, capsys))["hookSpecificOutput"]
    assert out["hookEventName"] == "PreToolUse"
    assert out["permissionDecision"] == "deny"
    assert "judge" in out["permissionDecisionReason"]
    (entry,) = log_entries()
    assert (entry["rule"], entry["agent_type"], entry["agent_id"], entry["tool"]) == (
        "screen-shell",
        "survey-screen",
        "a1",
        "Bash",
    )
    assert entry["input"] == "curl -s https://example.org"
    event["tool_input"] = {"command": "grep -n x docs/process.md"}
    assert run(["pretool"], event, monkeypatch, capsys) == ""
    assert len(log_entries()) == 1


def test_guard_error_lets_through(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """A guard's own error lets the call through, and is logged."""

    def broken(event: dict[str, Any]) -> None:
        raise RuntimeError("boom")

    monkeypatch.setattr(guard, "pretool", broken)
    assert run(["pretool"], {"tool_name": "Bash"}, monkeypatch, capsys) == ""
    (entry,) = log_entries()
    assert entry["rule"] == "guard-error"
    assert "boom" in entry["reason"]


def sheet_row(n: int, verdict: str = "", reason: str = "") -> str:
    """One row of a screening sheet."""
    return f"| {n} | {n:040x} | Title {n} | Abstract {n}. | {verdict} | {reason} |\n"


def screen_agent(tmp_path: Path, brief: str, last: str = "Every row in my range is judged.") -> dict[str, Any]:
    """A SubagentStop event for a screening agent whose transcript starts with `brief`."""
    transcript = tmp_path / "agent-a1.jsonl"
    first = {"type": "user", "message": {"role": "user", "content": brief}}
    transcript.write_text(json.dumps(first) + "\n" + json.dumps({"type": "assistant"}) + "\n")
    return {
        "hook_event_name": "SubagentStop",
        "agent_type": "survey-screen",
        "agent_id": "a1",
        "agent_transcript_path": str(transcript),
        "last_assistant_message": last,
        "stop_hook_active": False,
    }


BRIEF = (
    'Topic: topic. Job: Screening (docs/dispatch.md, "Briefs"), step 2 of the pass of 2026-11-11.\n'
    f"Scope: rows 2–3 of {T}/expand-screen.md.\n"
    "Handed over: none."
)


def test_stop_while_unjudged(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A screening agent is sent back while a row in its range is unjudged or `maybe`, at most three times."""
    rows = sheet_row(1) + sheet_row(2, "yes", "self-consuming loop") + sheet_row(3, "maybe", "unsure")
    (repo / T / "expand-screen.md").write_text("# Sheet\n\n" + SHEET_HEAD + rows + sheet_row(4))
    event = screen_agent(tmp_path, BRIEF)
    for _ in range(guard.SCREEN_STOP_TRIES):
        out = json.loads(run(["stop"], event, monkeypatch, capsys))
        assert out["decision"] == "block"
        assert "Rows 3 (1 of your range 2-3" in out["reason"]
    assert run(["stop"], event, monkeypatch, capsys) == ""
    rules = [e["rule"] for e in log_entries()]
    assert rules == ["screen-unjudged"] * guard.SCREEN_STOP_TRIES + ["screen-unjudged-gave-up"]
    assert log_entries()[0]["rows"] == [3]


def test_stop_allowed(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A judged range, a halt, another agent type, or a brief with no range: the agent may stop."""
    rows = sheet_row(1) + sheet_row(2, "yes", "self-consuming loop") + sheet_row(3, "no", "unrelated domain")
    (repo / T / "expand-screen.md").write_text(SHEET_HEAD + rows)
    assert run(["stop"], screen_agent(tmp_path, BRIEF), monkeypatch, capsys) == ""
    (repo / T / "expand-screen.md").write_text(SHEET_HEAD + sheet_row(2) + sheet_row(3))
    halted = screen_agent(tmp_path, BRIEF, "STOP: H9 — judge fails on every batch")
    assert run(["stop"], halted, monkeypatch, capsys) == ""
    other = screen_agent(tmp_path, BRIEF) | {"agent_type": "survey-pass"}
    assert run(["stop"], other, monkeypatch, capsys) == ""
    assert log_entries() == []
    assert run(["stop"], screen_agent(tmp_path, "Scope: some rows."), monkeypatch, capsys) == ""
    assert [e["rule"] for e in log_entries()] == ["screen-range-unknown"]


@pytest.mark.parametrize(
    ("text", "found"),
    [
        (BRIEF, (f"{T}/expand-screen.md", 2, 3)),
        (f"Scope: rows 101-200 of {T}/fringe-screen.md", (f"{T}/fringe-screen.md", 101, 200)),
        (f"Scope: rows 1 to 100.\nThe sheet: {T}/expand-screen.md", (f"{T}/expand-screen.md", 1, 100)),
        (f"Scope: row 104 of {T}/expand-screen.md", (f"{T}/expand-screen.md", 104, 104)),
        ("Scope: the whole sheet.", None),
    ],
)
def test_screen_range(text: str, found: tuple[str, int, int] | None) -> None:
    """The sheet and the range of rows, from a Screening brief."""
    assert guard.screen_range(text) == found


def test_log_failure_still_denies(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """A log that cannot be written does not swallow the refusal; a non-object input does not crash the hook."""
    monkeypatch.setenv("DEEPER_RESEARCH_GUARD_LOG", "/proc/nonexistent/guard.jsonl")
    event = {"tool_name": "Bash", "tool_input": {"command": "cat surveys/x.md"}, "agent_type": "survey-pass"}
    out = run(["pretool"], event, monkeypatch, capsys)
    assert json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"
    monkeypatch.setattr("sys.stdin", io.StringIO("[1]"))
    assert guard.main(["pretool"]) == 0
    assert capsys.readouterr().out == ""
