#!/bin/bash
# service_common.sh
# PID-file-based start/stop logic shared by start.sh/stop.sh in both the
# root (paid) and core (free) editions. Meant to be sourced, not executed.

sbu_start_service() {
    local project_dir="$1"
    local run_script="$2"
    local label="$3"

    local pid_file="$project_dir/service.pid"
    local log_dir="$project_dir/log"

    if [ ! -d "$log_dir" ]; then
        echo "creating log directory"
        mkdir "$log_dir"
    fi

    if [ -f "$pid_file" ]; then
        local pid
        pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null; then
            echo "Service is already running (PID: $pid)"
            exit 1
        else
            echo "Cleaning up old/stale PID file..."
            rm "$pid_file"
        fi
    fi

    echo "Starting ${label}..."

    nohup bash "$run_script" > /dev/null 2>&1 &
    echo $! > "$pid_file"

    echo "Service started in background."
}

sbu_stop_service() {
    local project_dir="$1"
    local pid_file="$project_dir/service.pid"

    if [ ! -f "$pid_file" ]; then
        echo "No PID file found. Service might already be stopped."
        exit 0
    fi

    local pid
    pid=$(cat "$pid_file")

    kill "$pid"

    echo "Waiting for service (PID: $pid) to stop..."
    for i in {1..5}; do
        if ! ps -p "$pid" > /dev/null; then
            echo "Service stopped successfully."
            rm "$pid_file"
            exit 0
        fi
        echo "Still waiting... ($i/5)"
        sleep 1
    done

    echo "Service did not stop gracefully. Forcing..."
    kill -9 "$pid"
    rm "$pid_file"
    echo "Service force-killed."
    exit 0
}
