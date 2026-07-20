#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib/service_common.sh"

PROJECT_DIR="$(pwd)"

sbu_stop_service "$PROJECT_DIR"
