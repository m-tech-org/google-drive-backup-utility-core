#!/usr/bin/env python3
# main.py — Google Drive Backup Utility, core edition (headless daemon only)

import argparse
import logging
import signal

from .helper.cli_helpers import exit_with_result, make_sigterm_handler

logger = logging.getLogger(__name__)

__author__ = "Towfiqul Islam"
__version__ = "1.0.0"
__license__ = "Elastic-2.0"


def parse_args():
    parser = argparse.ArgumentParser(description="Google Drive Backup Utility (core edition)")
    parser.add_argument('--headless', action='store_true',
                        help='Run the terminal daemon (default; kept for installer-script parity)')
    return parser.parse_args()


signal.signal(signal.SIGTERM, make_sigterm_handler(__version__))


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
    exit_with_result(result)
