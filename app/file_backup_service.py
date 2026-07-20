#!/usr/bin/env python3
# file_backup_service.py

import logging
from datetime import datetime

from .config_service import cfg, LOG_SEPERATOR
from .execution_service import exec_service as default_exec_service
from .execution_service import UPLOAD_STATUS_FAILED, UPLOAD_STATUS_UPLOADED
from .storage.storage_manager import storage_mgr as default_storage_mgr

logger = logging.getLogger(__name__)


class FileBackupService:
    def __init__(self, exec_service=None, storage_mgr=None):
        # Defaults to the core edition's own singletons; the Pro edition
        # injects its encryption-capable exec_service and extended-backend
        # storage_mgr instead — this is the seam that keeps this file shared
        # between both editions without duplicating it.
        self.exec_service = exec_service or default_exec_service
        self.storage_mgr = storage_mgr or default_storage_mgr
        self.folder_id = cfg.gdrive_folder_id
        self.file_backup_enabled = cfg.file_backup_enable

    def run_file_backup(self) -> list:
        errors = []
        if not self.file_backup_enabled:
            logger.warning("File Backup is disabled in .env file. To enable, set FILE_BACKUP_ENABLE=true")
            return errors
        logger.info(
            f"{LOG_SEPERATOR}File backup flow <> JOB STARTED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.{LOG_SEPERATOR}")

        try:
            self.exec_service.compress_source_items()

            files_to_upload = self.exec_service.get_files_to_upload()

            if not files_to_upload:
                logger.info("All files are already up to date. Nothing to compress or upload.")
                return errors
            success_count = 0
            deletable_files = []
            failed_files = []
            for file_path in files_to_upload:
                results = self.storage_mgr.upload(file_path)

                if any(status == UPLOAD_STATUS_UPLOADED for _, status in results):
                    success_count += 1

                failed_destinations = [name for name, status in results
                                       if status == UPLOAD_STATUS_FAILED]
                if failed_destinations:
                    # Keep the local file until every destination has it.
                    failed_files.append(file_path)
                    errors.extend(f"Upload to '{name}' failed for {file_path.name}"
                                  for name in failed_destinations)
                else:
                    deletable_files.append(file_path)

            self.exec_service.cleanup_local_temp(deletable_files)

            if failed_files:
                logger.warning(
                    f"{len(failed_files)} file(s) failed to upload and were kept locally for retry on the "
                    f"next run: {[f.name for f in failed_files]}")

            logger.info(
                f"{LOG_SEPERATOR}File backup flow <> JOB FINISHED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}. Uploaded {success_count} files.{LOG_SEPERATOR}")

        except Exception as e:
            logger.error(f"✗ Execution failed: {e}")
            errors.append(f"File backup job failed: {e}")

        return errors
