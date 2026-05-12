#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PID_FILE="${PID_FILE:-tmp/server.pid}"

if [[ ! -f "$PID_FILE" ]]; then
  echo "server pid file not found"
  exit 0
fi

server_pid="$(cat "$PID_FILE")"
if [[ -z "$server_pid" ]] || ! kill -0 "$server_pid" 2>/dev/null; then
  rm -f "$PID_FILE"
  echo "server not running"
  exit 0
fi

kill "$server_pid"
rm -f "$PID_FILE"
echo "server stopped: pid=$server_pid"
