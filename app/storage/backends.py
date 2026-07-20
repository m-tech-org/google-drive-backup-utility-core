#!/usr/bin/env python3
# backends.py — storage destinations for backup archives.
# Every backend implements:
#   upload(path)            -> 'uploaded' | 'exists' | 'failed'
#   apply_retention(days)   -> list of deleted file names (raises on failure)

import logging
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

from ..config_service import cfg
from ..execution_service import UPLOAD_STATUS_FAILED, UPLOAD_STATUS_UPLOADED

logger = logging.getLogger(__name__)

EMAIL_ATTACHMENT_WARN_BYTES = 25 * 1024 * 1024


class GDriveBackend:
    name = 'gdrive'

    def upload(self, path: Path) -> str:
        from ..execution_service import exec_service
        if not cfg.gdrive_folder_id:
            logger.error("gdrive destination: GDRIVE_FOLDER_ID is not set in .env")
            return UPLOAD_STATUS_FAILED
        return exec_service.upload_to_drive(path, cfg.gdrive_folder_id)

    def apply_retention(self, retention_days: int) -> list:
        from ..execution_service import exec_service, MANAGED_APP_PROPERTY_KEY
        service = exec_service.ensure_service()
        cutoff = (datetime.now() - timedelta(days=int(retention_days))).isoformat() + 'Z'
        query = (f"'{cfg.gdrive_folder_id}' in parents and createdTime < '{cutoff}' "
                 f"and trashed=false "
                 f"and appProperties has {{ key='{MANAGED_APP_PROPERTY_KEY}' and value='true' }}")
        results = service.files().list(q=query, fields='files(id, name)').execute().get('files', [])

        deleted = []
        for f in results:
            service.files().delete(fileId=f['id']).execute()
            logger.info(f"Retention[gdrive]: deleted {f['name']}")
            deleted.append(f['name'])
        return deleted


class EmailBackend:
    """Sends the archive as an email attachment using the NOTIFY_SMTP_* server
    settings and STORAGE_EMAIL_TO (falls back to NOTIFY_SMTP_TO).
    No apply_retention: sent mail lives in the recipient's inbox — retention
    does not apply to this destination."""
    name = 'email'

    def upload(self, path: Path) -> str:
        host = cfg.notify_smtp_host
        to_addr = cfg.storage_email_to or cfg.notify_smtp_to
        if not host or not to_addr:
            logger.error("email destination: NOTIFY_SMTP_HOST and STORAGE_EMAIL_TO "
                         "(or NOTIFY_SMTP_TO) must be set in .env")
            return UPLOAD_STATUS_FAILED

        size = path.stat().st_size
        if size > EMAIL_ATTACHMENT_WARN_BYTES:
            logger.warning(f"email destination: {path.name} is {size / (1024 * 1024):.0f} MB — "
                           f"most mail servers reject attachments over 25 MB")

        try:
            msg = EmailMessage()
            msg['Subject'] = f"[Backup] {path.name}"
            msg['From'] = cfg.notify_smtp_from or cfg.notify_smtp_user
            msg['To'] = to_addr
            msg.set_content(f"Backup archive attached: {path.name} "
                            f"({size / (1024 * 1024):.2f} MB)")
            msg.add_attachment(path.read_bytes(), maintype='application',
                               subtype='octet-stream', filename=path.name)

            with smtplib.SMTP(host, int(cfg.notify_smtp_port or 587), timeout=60) as server:
                server.starttls()
                if cfg.notify_smtp_user and cfg.notify_smtp_pass:
                    server.login(cfg.notify_smtp_user, cfg.notify_smtp_pass)
                server.send_message(msg)
            logger.info(f"Emailed backup to {to_addr}: {path.name}")
            return UPLOAD_STATUS_UPLOADED
        except Exception as e:
            logger.error(f"email destination failed for {path.name}: {e}")
            return UPLOAD_STATUS_FAILED

