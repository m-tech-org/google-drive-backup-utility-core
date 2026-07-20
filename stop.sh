#!/bin/bash

PROJECT_DIR="$(pwd)"
PID_FILE="$PROJECT_DIR/service.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "No PID file found. Service might already be stopped."
    exit 0
fi

PID=$(cat "$PID_FILE")

kill "$PID"

echo "Waiting for service (PID: $PID) to stop..."
for i in {1..5}; do
    if ! ps -p "$PID" > /dev/null; then
        echo "Service stopped successfully."
        rm "$PID_FILE"
        exit 0
    fi
    echo "Still waiting... ($i/5)"
    sleep 1
done

echo "Service did not stop gracefully. Forcing..."
kill -9 "$PID"
rm "$PID_FILE"
echo "Service force-killed."
exit 0
