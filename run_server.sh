#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8080}"
PYTHON_BIN="${PYTHON_BIN:-/home/gawain/anaconda3/envs/data_value_reasoning/bin/python}"
PID_FILE="${PID_FILE:-tmp/server.pid}"
LOG_FILE="${LOG_FILE:-logs/server.log}"

mkdir -p "$(dirname "$PID_FILE")" "$(dirname "$LOG_FILE")"

if [[ -f "$PID_FILE" ]]; then
  existing_pid="$(cat "$PID_FILE")"
  if [[ -n "$existing_pid" ]] && kill -0 "$existing_pid" 2>/dev/null; then
    echo "server already running: pid=$existing_pid"
    exit 0
  fi
  rm -f "$PID_FILE"
fi

export PYTHONPATH="$PWD/backend"
setsid "$PYTHON_BIN" -m uvicorn app.main:app --host "$HOST" --port "$PORT" >>"$LOG_FILE" 2>&1 < /dev/null &
server_pid="$!"
echo "$server_pid" >"$PID_FILE"

sleep 1
if ! kill -0 "$server_pid" 2>/dev/null; then
  rm -f "$PID_FILE"
  echo "server failed to start; last log lines:"
  tail -40 "$LOG_FILE" || true
  exit 1
fi

echo "server started: pid=$server_pid url=http://127.0.0.1:$PORT log=$LOG_FILE"
