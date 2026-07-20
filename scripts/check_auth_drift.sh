#!/bin/bash
# check_auth_drift.sh
#
# core/authenticate/authentication_service.py and
# core/app/helper/authentication_service.py are two intentionally-separate
# copies of the same OAuth flow (core/authenticate/ has to stay
# import-independent — see CLAUDE.md, "Authentication"). Because they can't
# be merged, a bugfix applied to one silently drifts from the other unless
# someone remembers to port it by hand.
#
# This diffs the two files against a reviewed baseline. Any change to
# either file that isn't reflected in the baseline fails the check —
# forcing a conscious "update the baseline" step, which is the moment to
# ask "should this actually have gone in both files?"
#
# Usage:
#   check_auth_drift.sh                 # verify against the baseline
#   check_auth_drift.sh --update-baseline   # accept the current diff

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

FILE_A="$REPO_ROOT/core/authenticate/authentication_service.py"
FILE_B="$REPO_ROOT/core/app/helper/authentication_service.py"
BASELINE="$SCRIPT_DIR/auth_drift.baseline.diff"

CURRENT_DIFF="$(diff -u \
    --label core/authenticate/authentication_service.py \
    --label core/app/helper/authentication_service.py \
    "$FILE_A" "$FILE_B" || true)"

if [[ "${1:-}" == "--update-baseline" ]]; then
    echo "$CURRENT_DIFF" > "$BASELINE"
    echo "Baseline updated: $BASELINE"
    exit 0
fi

if [ ! -f "$BASELINE" ]; then
    echo "No baseline found at $BASELINE."
    echo "Run: $0 --update-baseline"
    exit 1
fi

if ! diff -q <(echo "$CURRENT_DIFF") "$BASELINE" > /dev/null; then
    echo "core/authenticate/authentication_service.py and core/app/helper/authentication_service.py"
    echo "have drifted from the reviewed baseline diff."
    echo ""
    echo "If this drift is intentional (deliberately changed one but not the other),"
    echo "review it and run: $0 --update-baseline"
    echo "If it's accidental, port the missing change to the other file instead."
    echo ""
    echo "--- current diff vs baseline ---"
    diff <(echo "$CURRENT_DIFF") "$BASELINE" || true
    exit 1
fi

echo "OK: authentication_service.py duplication matches the reviewed baseline."
