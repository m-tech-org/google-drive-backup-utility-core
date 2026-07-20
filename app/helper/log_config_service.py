#!/usr/bin/env python3
# log_config_service.py

import logging
import sys
from datetime import time
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from .color_formatter import ColoredFormatter, custom_fmt


def _make_suffix_namer(log_file_path: str):
    def namer(default_name: str) -> str:
        p = Path(default_name)
        date_str = p.suffix.lstrip(".")
        date_compact = date_str.replace("-", "")
        base = Path(log_file_path)
        return str(base.parent / f"{base.stem}_{date_compact}{base.suffix}")

    return namer


def _timed_handler(log_file_path: str, level: int,
                   formatter: logging.Formatter, backup_count: int, ) -> TimedRotatingFileHandler:
    Path(log_file_path).parent.mkdir(parents=True, exist_ok=True)

    handler = TimedRotatingFileHandler(
        log_file_path,
        when="midnight",
        interval=1,
        backupCount=backup_count,
        encoding="utf-8",
        utc=False,
        atTime=time(0, 0, 0),
    )
    handler.namer = _make_suffix_namer(log_file_path)
    handler.setLevel(level)
    handler.setFormatter(formatter)

    dummy_record = logging.LogRecord("", logging.INFO, "", 0, "", (), None)
    if Path(log_file_path).exists() and handler.shouldRollover(dummy_record):
        handler.doRollover()

    return handler


def setup_logging(log_file_path: str, log_backup_count: int = 7):
    base = Path(log_file_path)
    error_log_path = str(base.parent / f"{base.stem}-error{base.suffix}")

    log_format = logging.Formatter(custom_fmt)

    main_handler = _timed_handler(log_file_path, logging.INFO, log_format, backup_count=log_backup_count)
    error_handler = _timed_handler(error_log_path, logging.ERROR, log_format, backup_count=log_backup_count)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(ColoredFormatter())

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    root_logger.addHandler(main_handler)
    root_logger.addHandler(error_handler)
    root_logger.addHandler(console_handler)

    for noisy in ("apscheduler", "googleapiclient", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
