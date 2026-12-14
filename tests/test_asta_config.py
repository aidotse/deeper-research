"""Tests for `deeper_research.asta_config`: where the Asta MCP server's config is found, and what is reported."""

import json
from pathlib import Path

import pytest

from deeper_research import asta_config

SERVER = {"type": "http", "url": "https://asta-tools.allen.ai/mcp/v1", "headers": {"x-api-key": "k-123"}}


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An empty home directory and repo root, and no named MCP config file."""
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    monkeypatch.setattr(asta_config, "ROOT", tmp_path / "repo")
    monkeypatch.delenv(asta_config.MCP_CONFIG, raising=False)
    (tmp_path / "home").mkdir()
    (tmp_path / "repo").mkdir()
    return tmp_path


def test_none_found_warns(home: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """With no server anywhere, it warns, names the variable, and returns 1."""
    assert asta_config.main(["--quiet"]) == 1
    out = capsys.readouterr().out
    assert "no Asta MCP server found" in out
    assert asta_config.MCP_CONFIG in out


def test_named_file_is_read(home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """A file named in the variable is found, as scope `mcp-config`, and the key is never printed."""
    given = home / "mcp.json"
    given.write_text(json.dumps({"mcpServers": {"asta": SERVER}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(given))
    assert asta_config.find() == ("mcp-config", SERVER)
    assert asta_config.main([]) == 0
    out = capsys.readouterr().out
    assert "mcp-config scope" in out
    assert "k-123" not in out


def test_named_file_comes_first(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The named file takes precedence over the user scope in ~/.claude.json, even where that has no key."""
    keyless = {**SERVER, "headers": {}}
    (home / "home" / ".claude.json").write_text(json.dumps({"mcpServers": {"asta": keyless}}))
    given = home / "mcp.json"
    given.write_text(json.dumps({"mcpServers": {"asta": SERVER}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(given))
    assert asta_config.find() == ("mcp-config", SERVER)


def test_missing_named_file_is_no_server(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A named file that does not exist means no server, even with one in the user scope."""
    (home / "home" / ".claude.json").write_text(json.dumps({"mcpServers": {"asta": SERVER}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(home / "absent.json"))
    assert asta_config.find() == (None, None)


def test_keyless_named_file_fails(
    home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A named file whose server has no key fails as any keyless server does."""
    given = home / "mcp.json"
    given.write_text(json.dumps({"mcpServers": {"asta": {**SERVER, "headers": {}}}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(given))
    assert asta_config.main(["--quiet"]) == 1
    assert "(mcp-config scope) has no x-api-key header" in capsys.readouterr().out


def test_named_file_is_the_only_one(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """With the variable set, the config files are not read: local scope's server does not count."""
    (home / "home" / ".claude.json").write_text(
        json.dumps({"projects": {str(home / "repo"): {"mcpServers": {"asta": SERVER}}}})
    )
    given = home / "mcp.json"
    given.write_text(json.dumps({"mcpServers": {}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(given))
    assert asta_config.find() == (None, None)


def test_empty_variable_reads_the_config_files(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty variable counts as unset."""
    (home / "home" / ".claude.json").write_text(json.dumps({"mcpServers": {"asta": SERVER}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, "")
    assert asta_config.find() == ("user", SERVER)


@pytest.mark.parametrize(
    "content", ["not json", "[1, 2]", '"text"', '{"mcpServers": null}', '{"mcpServers": {"asta": 3}}']
)
def test_malformed_named_file_warns(
    home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], content: str
) -> None:
    """A named file that is not JSON, or not shaped as an MCP config, is no server, with a warning naming the file."""
    given = home / "mcp.json"
    given.write_text(content)
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(given))
    assert asta_config.main(["--quiet"]) == 1
    assert f"in {given}, the file {asta_config.MCP_CONFIG} names" in capsys.readouterr().out


def test_malformed_headers_count_as_no_key(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Headers that are not an object mean no key, not a crash."""
    given = home / "mcp.json"
    given.write_text(json.dumps({"mcpServers": {"asta": {**SERVER, "headers": ["x-api-key"]}}}))
    monkeypatch.setenv(asta_config.MCP_CONFIG, str(given))
    assert asta_config.main(["--quiet"]) == 1
