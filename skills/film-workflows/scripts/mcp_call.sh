#!/usr/bin/env bash
# mcp_call.sh: call one tool of an MCP server over HTTP from a shell and save the text of its answer.
# Adapted from the wrapper used on the film projects (a plain JSON-RPC "tools/call" POST).
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  mcp_call.sh [--endpoint URL] TOOL 'JSON-ARGS' OUTFILE
  mcp_call.sh [--endpoint URL] --list OUTFILE

Calls one tool of an MCP server over HTTP (JSON-RPC "tools/call") and writes the text
of the result to OUTFILE, so every answer an agent used is kept on disk and any agent
can reach the server from a shell. --list writes the server's tool list (names,
descriptions, input schemas) as JSON instead.

Arguments:
  TOOL         the tool's name, e.g. get_guide
  JSON-ARGS    the tool's arguments as one JSON object, e.g. '{"topic":"motion"}' ('{}' for none)
  OUTFILE      where the text goes; written as OUTFILE.part and renamed, so a failed
               call never leaves a half-written or empty answer under the final name

Options:
  --endpoint URL   the server's MCP URL (or set MCP_ENDPOINT). Required.
  --timeout SEC    curl's time limit per attempt (default 120)
  -h, --help       this text

Environment:
  MCP_ENDPOINT     default for --endpoint
  MCP_AUTH_HEADER  optional, one full header line such as "Authorization: Bearer ...".
                   It is passed to curl through a private file descriptor and is never printed.

Behaviour:
  An empty or unparseable reply is retried once after two seconds (seen now and then
  on the films' server). A JSON-RPC error, or a tool result marked isError, exits 1
  with the message on stderr and leaves OUTFILE untouched.

Limits:
  Works with servers that answer a bare tools/call POST (plain JSON or one
  text/event-stream reply). A server that insists on an "initialize" handshake and a
  session id, or on an interactive sign-in, needs a real MCP client instead.

Examples:
  mcp_call.sh --endpoint https://claudia.gallery/mcp get_recipe '{}' ~/.cache/myfilm-scratch/mcp/recipe.md
  MCP_ENDPOINT=https://claudia.gallery/mcp mcp_call.sh get_guide '{"topic":"motion","offset":0,"max_chars":40000}' out/guide-motion.md
  mcp_call.sh --endpoint https://claudia.gallery/mcp --list out/tools.json
USAGE
}

endpoint="${MCP_ENDPOINT:-}"
timeout=120
list=0
pos=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --endpoint) endpoint="${2:?--endpoint needs a URL}"; shift 2 ;;
    --timeout) timeout="${2:?--timeout needs seconds}"; shift 2 ;;
    --list) list=1; shift ;;
    --) shift; while [ $# -gt 0 ]; do pos+=("$1"); shift; done ;;
    *) pos+=("$1"); shift ;;
  esac
done

if [ -z "$endpoint" ]; then echo "mcp_call.sh: no endpoint (use --endpoint URL or set MCP_ENDPOINT)" >&2; exit 2; fi
command -v curl >/dev/null || { echo "mcp_call.sh: curl not found" >&2; exit 2; }
command -v python3 >/dev/null || { echo "mcp_call.sh: python3 not found" >&2; exit 2; }

if [ "$list" = 1 ]; then
  [ ${#pos[@]} -eq 1 ] || { usage >&2; exit 2; }
  out="${pos[0]}"
  body='{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
else
  [ ${#pos[@]} -eq 3 ] || { usage >&2; exit 2; }
  out="${pos[2]}"
  body=$(python3 -c '
import json, sys
try:
    a = json.loads(sys.argv[2])
except ValueError as e:
    sys.exit("mcp_call.sh: JSON-ARGS is not valid JSON: %s" % e)
if not isinstance(a, dict):
    sys.exit("mcp_call.sh: JSON-ARGS must be a JSON object")
print(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": sys.argv[1], "arguments": a}}))
' "${pos[0]}" "${pos[1]}")
fi

mkdir -p "$(dirname -- "$out")"
part="$out.part"

fetch() {
  if [ -n "${MCP_AUTH_HEADER:-}" ]; then
    # the header travels in a curl config read from a file descriptor, not on the command line
    curl -sS --max-time "$timeout" -A "mcp-call-sh" \
      -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
      -K <(printf 'header = "%s"\n' "${MCP_AUTH_HEADER//\"/\\\"}") \
      "$endpoint" -d "$body"
  else
    curl -sS --max-time "$timeout" -A "mcp-call-sh" \
      -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
      "$endpoint" -d "$body"
  fi
}

# exit codes of the parser: 0 written, 1 server or tool error, 3 empty or unparseable (retry)
parse() {
  LIST="$list" python3 -c '
import json, os, sys
raw = sys.stdin.read()
t = raw
for line in raw.splitlines():
    if line.startswith("data:"):
        t = line[5:]
if not t.strip():
    sys.exit(3)
try:
    d = json.loads(t)
except ValueError:
    sys.exit(3)
if "error" in d:
    sys.stderr.write("mcp_call.sh: server error: %s\n" % json.dumps(d["error"]))
    sys.exit(1)
res = d.get("result") or {}
if os.environ.get("LIST") == "1":
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0)
text = "\n".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
if res.get("isError"):
    sys.stderr.write("mcp_call.sh: the tool reported an error: %s\n" % text[:2000])
    sys.exit(1)
if not text.strip():
    sys.exit(3)
print(text)
'
}

attempt() {
  local rc=0
  fetch | parse > "$part" || rc=$?
  return $rc
}

rc=0
attempt || rc=$?
if [ "$rc" = 3 ] || { [ "$rc" != 0 ] && [ "$rc" != 1 ]; }; then
  echo "mcp_call.sh: empty or unreadable reply, retrying once" >&2
  sleep 2
  rc=0
  attempt || rc=$?
fi
if [ "$rc" != 0 ]; then
  rm -f -- "$part"
  [ "$rc" = 3 ] && echo "mcp_call.sh: no usable reply after one retry" >&2
  exit 1
fi
mv -f -- "$part" "$out"
echo "$out ($(wc -c < "$out" | tr -d ' ') bytes)"
