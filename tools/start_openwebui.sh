#!/usr/bin/env bash
# Start Open WebUI the way its launcher does — DATA_DIR, secret key, and the goldfishbowl endpoint.
#
# WHY THIS EXISTS: launching `open-webui.exe serve` with a bare environment (no DATA_DIR) makes 0.13.x
# create a FRESH database inside the package
# (`...uv/tools/open-webui/Lib/site-packages/open_webui/data/webui.db`), so the UI comes up in
# onboarding mode asking to create an administrator — while the real DB with the user, the chats and
# the model config sits untouched in C:\Users\<user>\open-webui\data. Nothing is lost; the process was
# just never told where the data lives.
#
# Values are read from the launcher (_launcher.cmd) and the Hermes .env, so there is still ONE copy of
# each secret on disk:
#   DATA_DIR, WEBUI_SECRET_KEY, WEBUI_NAME, endpoints   <- start-openwebui.cmd
#   the goldfishbowl API key                            <- %LOCALAPPDATA%/hermes/.env
set -u

OWUI_DIR="${OPEN_WEBUI_HOME:-/c/Users/gsfny/open-webui}"
LAUNCHER="${OPEN_WEBUI_LAUNCHER:-$OWUI_DIR/start-openwebui.cmd}"
if [ ! -f "$LAUNCHER" ]; then
  for c in /c/Users/gsfny/open-webui/start-openwebui.cmd "$OWUI_DIR/start-openwebui.cmd"; do
    [ -f "$c" ] && LAUNCHER="$c" && break
  done
fi

env_from_launcher() {   # $1 = variable name
  [ -n "${LAUNCHER:-}" ] && [ -f "$LAUNCHER" ] || return 0
  grep -i "^set \"$1=" "$LAUNCHER" | head -1 | sed -e 's/^[^=]*=//' -e 's/"$//' | tr -d '\r'
}

export OW_DIR_RESOLVED="${OW_DIR_RESOLVED:-$(env_from_launcher OW_DIR)}"

# expand %VAR% references the launcher leaves in its values (DATA_DIR is written as
# "%OW_DIR%\data", so copying it literally sends Open WebUI to a fresh directory named "%OW_DIR%")
expand_bat() {
  local v="$1"
  v="${v//%OW_DIR%/${OW_DIR_RESOLVED:-}}"
  printf '%s' "$v"
}

export DATA_DIR="${DATA_DIR:-$(expand_bat "$(env_from_launcher DATA_DIR)")}"
export WEBUI_SECRET_KEY="${WEBUI_SECRET_KEY:-$(env_from_launcher WEBUI_SECRET_KEY)}"
export WEBUI_NAME="${WEBUI_NAME:-$(env_from_launcher WEBUI_NAME)}"
export OPENAI_API_BASE_URL="${OPENAI_API_BASE_URL:-$(env_from_launcher OPENAI_API_BASE_URL)}"
export OPENAI_API_BASE_URLS="${OPENAI_API_BASE_URLS:-$OPENAI_API_BASE_URL}"
export ENABLE_OPENAI_API="${ENABLE_OPENAI_API:-true}"
export ENABLE_OLLAMA_API="${ENABLE_OLLAMA_API:-false}"
export WEBUI_AUTH="${WEBUI_AUTH:-true}"

ENVF="$LOCALAPPDATA/hermes/.env"
if [ -z "${OPENAI_API_KEY:-}" ] && [ -f "$ENVF" ]; then
  OPENAI_API_KEY="$(grep -h '^GOLDFISHBOWL_API_KEY=' "$ENVF" | head -1 | cut -d= -f2- | tr -d '"' | tr -d '\r')"
  export OPENAI_API_KEY
fi

echo "OWUI start:"
echo "  DATA_DIR     = ${DATA_DIR:-<UNSET — this is the bug>}"
echo "  WEBUI_NAME   = ${WEBUI_NAME:-<unset>}"
echo "  API base     = ${OPENAI_API_BASE_URL:-<unset>}"
echo "  secret key   = ${WEBUI_SECRET_KEY:+set (${#WEBUI_SECRET_KEY} chars)}${WEBUI_SECRET_KEY:-MISSING}"
echo "  API key      = ${OPENAI_API_KEY:+set (${#OPENAI_API_KEY} chars)}${OPENAI_API_KEY:-MISSING}"
echo

if [ -z "${DATA_DIR:-}" ]; then
  echo "REFUSING to start: DATA_DIR is empty, which makes Open WebUI create a fresh empty DB and" >&2
  echo "present onboarding instead of your data. Pass DATA_DIR=... explicitly." >&2
  exit 2
fi

mkdir -p "$DATA_DIR"
cd "$OWUI_DIR" 2>/dev/null || true
exec "$HOME/.local/bin/open-webui.exe" serve --host 0.0.0.0 --port 8080
