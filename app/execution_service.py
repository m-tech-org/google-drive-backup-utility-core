#!/usr/bin/env python3
# execution_service.py

import logging
import shutil
import time
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
from pathlib import Path
from typing import List

from .compress_service import arc
from .config_service import cfg
from .google_drive_service import GoogleDriveService

logger = logging.getLogger(__name__)

UPLOAD_STATUS_UPLOADED = 'uploaded'
UPLOAD_STATUS_EXISTS = 'exists'
UPLOAD_STATUS_FAILED = 'failed'
UPLOAD_RETRY_ATTEMPTS = 3
UPLOAD_RETRY_BASE_DELAY_SECONDS = 5
# Files uploaded by this tool are tagged so the retention policy only ever
# deletes what this tool created, never other files in a shared folder.
MANAGED_APP_PROPERTY_KEY = 'gdbu-managed'


def gd_service():
    return GoogleDriveService()


class ExecutionService:
    def __init__(self):
        self.drive_service = None
        self.gdrive_folder_id = cfg.gdrive_folder_id
        self.source_dirs = cfg.source_dirs
        self.temp_dir = cfg.temp_dir

    def refresh_config(self):
        """Re-reads the settings this singleton cached at construction time —
        called after the UI settings dialog saves changes to .env, so a
        process restart isn't needed for them to take effect."""
        self.gdrive_folder_id = cfg.gdrive_folder_id
        self.source_dirs = cfg.source_dirs
        self.temp_dir = cfg.temp_dir

    def ensure_service(self):
        if not self.drive_service:
            self.drive_service = gd_service()
        return self.drive_service.get_drive_service()

    def client(self):
        if not self.drive_service:
            self.drive_service = gd_service()
        return self.drive_service.client

    def get_remote_filenames(self, folder_id: str) -> set:
        service = self.ensure_service()
        try:
            query = f"'{folder_id}' in parents and trashed=false"
            results = service.files().list(q=query, fields='files(name)').execute()
            return {f['name'] for f in results.get('files', [])}
        except Exception as e:
            logger.error(f"Could not fetch remote file list: {e}")
            return set()

    def post_compress(self, archive_path):
        """Hook for post-compression processing (e.g. encryption in the Pro
        edition). No-op here — encryption isn't part of the core edition."""
        pass

    def compress_source_items(self):
        paths = [p.strip() for p in self.source_dirs.split(',') if p.strip()]

        for path_str in paths:
            item_path = Path(path_str)

            if not item_path.exists():
                logging.warning(f"Path not found: {path_str}")
                continue

            if not cfg.compress_enable:
                logger.warning("File Compression is disabled in .env file. To enable, set COMPRESS_ENABLE=true")
            else:
                archive = arc.compress_item(item_path, Path(self.temp_dir))
                self.post_compress(archive)

    def upload_to_drive(self, file_path: Path, folder_id: str) -> str:
        service = self.ensure_service()
        try:
            query = f"name='{file_path.name}' and '{folder_id}' in parents and trashed=false"
            exists = service.files().list(q=query, fields='files(id)').execute().get('files')
            if exists:
                logger.info(f"Skipping (Already on Drive): {file_path.name}")
                return UPLOAD_STATUS_EXISTS
        except Exception as e:
            logger.error(f"Could not check Drive for existing {file_path.name}: {e}")
            return UPLOAD_STATUS_FAILED

        last_error = None
        for attempt in range(1, UPLOAD_RETRY_ATTEMPTS + 1):
            try:
                media = MediaFileUpload(str(file_path), resumable=True)
                service.files().create(
                    body={
                        'name': file_path.name,
                        'parents': [folder_id],
                        'appProperties': {MANAGED_APP_PROPERTY_KEY: 'true'},
                    },
                    media_body=media
                ).execute()
                logger.info(f"Uploaded: {file_path.name}")
                return UPLOAD_STATUS_UPLOADED
            except Exception as e:
                last_error = e
                if attempt < UPLOAD_RETRY_ATTEMPTS:
                    delay = UPLOAD_RETRY_BASE_DELAY_SECONDS * (2 ** (attempt - 1))
                    logger.warning(
                        f"Upload attempt {attempt}/{UPLOAD_RETRY_ATTEMPTS} failed for {file_path.name}: {e}. "
                        f"Retrying in {delay}s")
                    time.sleep(delay)

        logger.error(f"Upload failed for {file_path.name} after {UPLOAD_RETRY_ATTEMPTS} attempts: {last_error}")
        return UPLOAD_STATUS_FAILED

    def get_files_to_upload(self):
        return [f for f in Path(self.temp_dir).iterdir()
                if f.is_file() and not f.name.startswith('.')]

    @staticmethod
    def cleanup_local_temp(files: List[Path]):
        for f in files:
            try:
                logger.warning(f"Deleting temp file {f.name}")
                if f.is_dir():
                    shutil.rmtree(f)
                elif f.is_file():
                    f.unlink()
            except Exception as e:
                logger.warning(f"Could not delete temp file {f.name}: {e}")


exec_service = ExecutionService()
