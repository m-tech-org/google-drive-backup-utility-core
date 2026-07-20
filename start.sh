#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib/service_common.sh"

PROJECT_DIR="$(pwd)"
RUN_SCRIPT="$PROJECT_DIR/run.sh"

sbu_start_service "$PROJECT_DIR" "$RUN_SCRIPT" "Google Drive Backup Utility (core)"
