#!/usr/bin/env python3
# log_reader.py

import os
import time
import sys
import argparse
from pathlib import Path

from dotenv import load_dotenv


def read_log(lines_to_read=10):
    print("Initializing environment")
    init_env()

    file_path_env = os.getenv('LOG_FILE_PATH', None)
    file_name = os.getenv('LOG_FILE_NAME', 'backup_service.log')

    print(f"LOG_FILE_PATH: {file_path_env}")
    print(f"LOG_FILE_NAME: {file_name}")

    if file_path_env:
        log_dir = Path(file_path_env).resolve()
    else:
        log_dir = (Path(__file__).parent / "log").resolve()

    log_file_path = log_dir / file_name

    if not log_dir.exists():
        print(f"Directory not found. Creating: {log_dir}")
        log_dir.mkdir(parents=True, exist_ok=True)

    if not log_file_path.exists():
        print(f"Error: Log file '{file_name}' does not exist in {log_dir}")
        return

    print(f"Reading log file: {log_file_path}")

    try:
        with open(log_file_path, 'r') as f:
            # Move to the end
            f.seek(0, 2)
            file_size = f.tell()

            # Simple logic to jump back roughly enough bytes for the last N lines
            # Assuming average line length of 100 characters
            buffer = 1024 * lines_to_read // 10
            if file_size > buffer:
                f.seek(file_size - buffer)
            else:
                f.seek(0)

            # Clear the partial line we might have jumped into
            if file_size > buffer:
                f.readline()

            while True:
                line = f.readline()
                time.sleep(0.01)
                if not line:
                    continue
                print(line.rstrip())
    except KeyboardInterrupt:
        print(f"\nLog reding stopped")
    except Exception as e:
        print(f"An error occurred while reading: {e}")


def init_env():
    env_path = get_project_dir() / ".env"
    if not env_path.exists():
        raise FileNotFoundError(f".env missing at {env_path}")
    load_dotenv(env_path, override=True)


def get_project_dir() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="")

    parser.add_argument('count', type=int, nargs='?', default=10, help="Number of lines to show (e.g., 100). Default: 10")

    args = parser.parse_args()

    read_log(args.count)


if __name__ == "__main__":
    main()
