#!/usr/bin/env python3
# main.py — Google Drive Backup Utility, core edition (headless daemon only)

import argparse
import logging
import signal
import sys

logger = logging.getLogger(__name__)

__author__ = "Towfiqul Islam"
__version__ = "1.0.0"
__license__ = "Elastic-2.0"


def parse_args():
    parser = argparse.ArgumentParser(description="Google Drive Backup Utility (core edition)")
    parser.add_argument('--headless', action='store_true',
                        help='Run the terminal daemon (default; kept for installer-script parity)')
    return parser.parse_args()


def handle_sigterm(sig, frame):
    logger.info(f"Gracefully Stopping Backup Service v{__version__}")
    raise KeyboardInterrupt


signal.signal(signal.SIGTERM, handle_sigterm)


def main():
    try:
        from .job_integration_service import start_jobs
        from .scheduler_service import start_scheduler

        logger.info(f"Starting Backup Service v{__version__}")
        start_scheduler(start_jobs)
        return 0
    except KeyboardInterrupt:
        return 0, "Service stopped by user or system (SIGTERM/Ctrl+C)."
    except Exception as e:
        return 1, f"Error occurred: {e}"


if __name__ == '__main__':
    parse_args()

    result = main()

    if isinstance(result, tuple):
        exit_code, message = result
        if message:
            print(message)
        sys.exit(exit_code)
    else:
        sys.exit(result)
