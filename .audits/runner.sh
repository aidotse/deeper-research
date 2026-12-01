#!/usr/bin/env bash
# The simulation runner and its blind scratch copy (docs/audits.md, "Roles").
#
#   runner.sh build                     rebuild the copy from the repo's working tree. Run it after restoring a
#                                       checkpoint, before every launch. The copy has no .audits/, docs/roadmap.md,
#                                       docs/audits.md or tests/, and a one-commit git history of its own.
#   runner.sh run <prompt> <out.json> [<session-id>]
#                                       launch a headless Claude Code session in the copy, with the prompt file on
#                                       stdin and the fixed tool allowlist below; its JSON result goes to <out.json>.
#                                       With a session id, resume that session instead, e.g. with a halt's decision.
#                                       Limits (docs/audits.md, "Limits"): LIMIT_TIME (default 3h, for timeout) and
#                                       LIMIT_TURNS (default 300, the runner's own turns), set in the environment.
#                                       The session runs without the user's own layers: no user settings (so no
#                                       user hooks, such as rtk's) and no ANTHROPIC_BASE_URL (so no proxy, such as
#                                       headroom), and with no MCP server but Asta. It runs with DEEPER_RESEARCH_PASS=1, so the pass's guards
#                                       (deeper_research/guard.py) hold for the main session too. It refuses to
#                                       start without S2_API_KEY, unless S2_LOCAL names a local snapshot of
#                                       Semantic Scholar, which needs no key (docs/external_services.md).
#   runner.sh collect <topic> [<log>]   after a run: list every file the runner wrote or deleted in the copy, and
#                                       every refusal of the guards; then copy the topic's files back into the repo
#                                       (survey, output, bib, graphs), and the guards' log to <log> if given.
#                                       A change outside them is a finding; it is listed, never copied back.
set -euo pipefail
REPO="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
SCRATCH="${SCRATCH:-/tmp/deeper-research-sim}"
LIMIT_TIME="${LIMIT_TIME:-3h}"
LIMIT_TURNS="${LIMIT_TURNS:-300}"

# What a pass's main session and its agents need, and nothing else. A call outside it is denied, and
# shows in the runner's report as a tool failure.
ALLOWED="Agent,ToolSearch,Read,Write,Edit,Grep,Glob,WebSearch,WebFetch,mcp__asta__*"
ALLOWED+=",Bash(python3:*),Bash(uv run:*),Bash(mdformat:*)"
ALLOWED+=",Bash(ls:*),Bash(wc:*),Bash(head:*),Bash(tail:*),Bash(grep:*),Bash(jq:*)"

case "${1:-}" in
build)
  rm -rf "$SCRATCH"
  mkdir -p "$SCRATCH"
  rsync -a \
    --exclude .git --exclude .audits --exclude tests \
    --exclude docs/roadmap.md --exclude docs/audits.md \
    --exclude .venv --exclude .serena --exclude __pycache__ \
    --exclude .claude/worktrees --exclude .claude/settings.local.json --exclude .claude/guard.jsonl \
    "$REPO"/ "$SCRATCH"/
  cd "$SCRATCH"
  git init -q
  git add -A
  git -c user.name=runner -c user.email=runner@localhost commit -qm "scratch copy for a simulation runner"
  # the copy's environment, built now: the guards' hook runs through uv on the first tool call, within its timeout
  uv sync --frozen --quiet
  echo "scratch copy at $SCRATCH: $(git log --oneline | head -1)"
  ;;
run)
  PROMPT="$(realpath "${2:?usage: runner.sh run <prompt> <out.json> [<session-id>]}")"
  OUT="$(realpath -m "${3:?usage: runner.sh run <prompt> <out.json> [<session-id>]}")"
  RESUME=()
  if [ -n "${4:-}" ]; then RESUME=(--resume "$4"); fi
  [ -d "$SCRATCH/.git" ] || { echo "no scratch copy at $SCRATCH: run build first" >&2; exit 1; }
  # The scripts need the key only for the live API; with S2_LOCAL set, deeper_research/net.py sends nothing there.
  # As in net.py: a blank S2_LOCAL counts as unset, and any other value must be an http or https URL. Checked here, a
  # bad value stops the launch, rather than the paid session at its first script.
  S2_BASE="$(printf '%s' "${S2_LOCAL:-}" | tr -d '[:space:]')"
  case "$S2_BASE" in
  "")
    [ -n "${S2_API_KEY:-}" ] ||
      { echo "S2_API_KEY is not set: export it in ~/.profile, or set S2_LOCAL (docs/external_services.md)" >&2; exit 1; }
    echo "Semantic Scholar: the live API"
    ;;
  http://* | https://*) echo "Semantic Scholar: the local snapshot at $S2_BASE" ;;
  *) echo "S2_LOCAL=$S2_BASE: expected an http or https URL, such as http://127.0.0.1:8282" >&2; exit 1 ;;
  esac
  mkdir -p "$(dirname "$OUT")"
  # Without user settings, the session loses the user-scope MCP servers, Asta among them: hand it Asta's entry from
  # ~/.claude.json (this repo's local scope first, then user scope), and no other server. The entry holds the key, so
  # it goes in a private temporary file outside the copy, removed on exit, never on the command line.
  MCP="$(mktemp)"
  trap 'rm -f "$MCP"' EXIT
  jq -e --arg repo "$REPO" '{mcpServers: {asta: (.projects[$repo].mcpServers.asta // .mcpServers.asta)}}
    | select(.mcpServers.asta != null)' ~/.claude.json > "$MCP" ||
    { echo "no Asta MCP server in ~/.claude.json: add it as README.md says" >&2; exit 1; }
  cd "$SCRATCH"
  # --allowedTools takes several values, so the prompt goes on stdin, never as an argument after it
  CODE=0
  # without the user's settings, proxy and other MCP servers, and with the guards on (see the usage above). Headless
  # `claude -p` stops background agents still running 10 minutes after the last turn; a runner that waits on its agents
  # needs it to wait as long as they take (the user's decision, 2026-11-25), within LIMIT_TIME.
  # DEEPER_RESEARCH_MCP_CONFIG names that file for deeper_research/asta_config.py, which the session-start hook and the
  # preflight run: the copy is not this repo's path, so its local scope in ~/.claude.json does not apply there.
  timeout "$LIMIT_TIME" env -u ANTHROPIC_BASE_URL DEEPER_RESEARCH_PASS=1 CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 \
    DEEPER_RESEARCH_MCP_CONFIG="$MCP" \
    claude -p --output-format json --max-turns "$LIMIT_TURNS" "${RESUME[@]}" \
    --setting-sources project,local --mcp-config "$MCP" --strict-mcp-config \
    --allowedTools "$ALLOWED" < "$PROMPT" > "$OUT" || CODE=$?
  if [ "$CODE" = 124 ]; then
    echo "LIMIT: wall-clock time ($LIMIT_TIME) reached; the run was stopped. Its session's transcript is the record."
    exit 2
  fi
  python3 - "$OUT" <<'EOF'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except ValueError:
    sys.exit(f"no JSON result in {sys.argv[1]}")
keys = ("session_id", "subtype", "is_error", "num_turns", "duration_ms", "total_cost_usd")
print(" ".join(f"{k}={d.get(k)}" for k in keys))
if d.get("api_error"):
    print(f"API ERROR: {d.get('api_error')} ({d.get('api_error_status')}): {d.get('result')}")
    print(f"The run stopped on it after {d.get('num_turns')} turns. Collect and review what it did before rebuilding the copy.")
if d.get("subtype") == "error_max_turns":
    print("LIMIT: the runner's turns reached their limit; the run was stopped.")
EOF
  ;;
collect)
  TOPIC="${2:?usage: runner.sh collect <topic> [<log>]}"
  LOGTO=""
  if [ -n "${3:-}" ]; then LOGTO="$(realpath -m "$3")"; fi
  cd "$SCRATCH"
  # every file written since the build, ignored files included; deletions show in git status
  # .serena/ and __pycache__/ are written by the user-level Serena server and by Python, not by the runner, and
  # .claude/guard.jsonl by the guards; .venv/ by uv, on the first script run in the copy
  CHANGED="$(find . \( -path ./.git -o -path ./.serena -o -path ./.venv -o -name __pycache__ \) -prune -o \
    -type f -newer .git/HEAD -print | { grep -vx './.claude/guard.jsonl' || true; } | sed 's#^\./##' | sort)"
  echo "written in the copy since the build:"
  echo "${CHANGED:-none}" | sed 's/^/  /'
  echo "deleted:"
  git status --short | grep '^ D' | sed 's/^/  /' || echo "  none"
  echo "outside the topic's files:"
  echo "$CHANGED" | grep -vE "^((surveys|outputs)/$TOPIC\.md|bib/$TOPIC\.bib|graphs/$TOPIC/.*|runner-report\.md)$" |
    grep . | sed 's/^/  /' || echo "  none"
  for f in "surveys/$TOPIC.md" "outputs/$TOPIC.md" "bib/$TOPIC.bib"; do
    if [ -e "$f" ]; then cp "$f" "$REPO/$f"; fi
  done
  if [ -d "graphs/$TOPIC" ]; then
    mkdir -p "$REPO/graphs/$TOPIC"
    rsync -a --delete "graphs/$TOPIC/" "$REPO/graphs/$TOPIC/"
  fi
  echo "copied the topic's files back to $REPO"
  # every refusal of the guards is a finding: the rule an agent tried to break (deeper_research/guard.py). The log
  # also holds the guards' own notes and errors, counted apart. A line that is not JSON is skipped, not fatal.
  LOG=.claude/guard.jsonl
  if [ -s "$LOG" ]; then
    jq -R -s -r '[split("\n")[] | fromjson? | select(type == "object")]
      | [.[] | select(.rule | IN("guard-error", "screen-unjudged-gave-up", "screen-range-unknown"))] as $notes
      | "refused by the guards: \(length - ($notes | length)); the guards'"'"' own notes and errors: \($notes | length)",
        (.[] | "  \(.time) \(.agent_type) \(.rule): \(.input // .reason // "" | tostring | .[0:160])")' "$LOG"
    if [ -n "$LOGTO" ]; then cp "$LOG" "$LOGTO" && echo "the guards' log copied to $LOGTO"; fi
  else
    echo "refused by the guards: 0"
  fi
  ;;
*)
  sed -n '2,/^set -euo/p' "$0" | sed '$d'
  exit 1
  ;;
esac
