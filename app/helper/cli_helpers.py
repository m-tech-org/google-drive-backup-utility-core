#!/usr/bin/env python3
# cli_helpers.py

import logging
import sys

logger = logging.getLogger(__name__)


def make_sigterm_handler(version: str):
    def handle_sigterm(sig, frame):
        logger.info(f"Gracefully Stopping Backup Service v{version}")
        raise KeyboardInterrupt

    return handle_sigterm


def exit_with_result(result):
    """result is main()'s return value: an int exit code, or an
    (exit_code, message) tuple."""
    if isinstance(result, tuple):
        exit_code, message = result
        if message:
            print(message)
        sys.exit(exit_code)
    else:
        sys.exit(result)
