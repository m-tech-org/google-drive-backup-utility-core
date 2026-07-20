#!/bin/bash

PROJECT_DIR="$(pwd)"
RUN_SCRIPT="$PROJECT_DIR/run.sh"
PID_FILE="$PROJECT_DIR/service.pid"
LOG_DIR="$PROJECT_DIR/log"

if [ ! -d "$LOG_DIR" ]; then
  echo "creating log directory"
  mkdir "$LOG_DIR"
fi

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null; then
        echo "Service is already running (PID: $PID)"
        exit 1
    else
        echo "Cleaning up old/stale PID file..."
        rm "$PID_FILE"
    fi
fi

echo "Starting Google Drive Backup Utility (core)..."

nohup bash "$RUN_SCRIPT" > /dev/null 2>&1 &
echo $! > "$PID_FILE"

echo "Service started in background."
