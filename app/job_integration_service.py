#!/usr/bin/env python3
# job_integration_service.py

from .file_backup_service import FileBackupService


def start_jobs():
    return FileBackupService().run_file_backup()
