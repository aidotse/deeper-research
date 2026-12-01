"""Report whether Claude Code's Asta MCP server is configured with an API key, without printing the key.

Usage: uv run python -m deeper_research.asta_config [--quiet]

`claude mcp add ... --header "x-api-key: $ASTA_API_KEY"` expands the variable when the server is added, so the key
lives in the stored MCP config, not in the environment of later sessions. This reads that config, in Claude Code's
order of precedence: local scope (~/.claude.json, under this project), project scope (.mcp.json), user scope
(~/.claude.json). A session given its MCP servers with `--mcp-config`, as the audit runner's is, names that file in
DEEPER_RESEARCH_MCP_CONFIG, and then only that file is read. It prints the scope found and whether an `x-api-key`
header is set, and exits 1 if there is no Asta server or no key. --quiet prints only a warning, and nothing when all is
well (for the session-start hook).

Nothing is sent anywhere; the key is never printed.
"""

import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
# Names an MCP config file the session was started with, such as `claude --mcp-config <file>`; Claude Code does not
# tell its hooks or scripts which one it was.
MCP_CONFIG = "DEEPER_RESEARCH_MCP_CONFIG"


def load(path: Path) -> dict[str, Any]:
    """Return a JSON file's object, or an empty dict where the file is missing, unreadable, or not a JSON object."""
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def get(data: dict[str, Any], *keys: str) -> dict[str, Any]:
    """Return the object under `keys`, or an empty dict where any step is missing or not an object."""
    for key in keys:
        data = data.get(key)  # type: ignore[assignment]
        if not isinstance(data, dict):
            return {}
    return data


def find() -> tuple[str, dict[str, Any]] | tuple[None, None]:
    """Return the scope and config of the Asta MCP server that takes precedence, or (None, None) if there is none.

    A file named in DEEPER_RESEARCH_MCP_CONFIG is the only one read: a session started with `--strict-mcp-config` uses
    no other, and one that is not names it only to say where its servers come from.
    """
    given = os.environ.get(MCP_CONFIG, "")
    if given:
        scopes = [("mcp-config", get(load(Path(given)), "mcpServers"))]
    else:
        home = load(Path.home() / ".claude.json")
        scopes = [
            ("local", get(home, "projects", str(ROOT), "mcpServers")),
            ("project", get(load(ROOT / ".mcp.json"), "mcpServers")),
            ("user", get(home, "mcpServers")),
        ]
    for scope, servers in scopes:
        if isinstance(servers.get("asta"), dict):
            return scope, servers["asta"]
    return None, None


def main(argv: list[str]) -> int:
    """Report whether the Asta server is configured with a key: return 0 if it is, 1 if not."""
    quiet = "--quiet" in argv
    scope, server = find()
    if server is None:
        given = os.environ.get(MCP_CONFIG, "")
        where = (
            f"in {given}, the file {MCP_CONFIG} names, or that file could not be read"
            if given
            else f"in Claude Code's config files (~/.claude.json, .mcp.json). If this session was given Asta with "
            f"--mcp-config, name that file in {MCP_CONFIG}"
        )
        print(f'WARNING: no Asta MCP server found {where}; see docs/external_services.md, "Configuration"')
        return 1
    key = next((str(v) for k, v in get(server, "headers").items() if k.lower() == "x-api-key"), "")
    # An unexpanded "$ASTA_API_KEY" or "${ASTA_API_KEY}" left in a project .mcp.json is expanded by Claude Code
    # from the environment at startup.
    if key.lstrip("${").startswith("ASTA_API_KEY"):
        key = os.environ.get("ASTA_API_KEY", "")
    if not key.strip():
        print(
            f"WARNING: the Asta MCP server ({scope} scope) has no x-api-key header; anonymous rate limits apply, "
            "and a pass halts at preflight (H1)"
        )
        return 1
    if not quiet:
        print(f"Asta: configured ({scope} scope, {server.get('url')}), x-api-key set")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
