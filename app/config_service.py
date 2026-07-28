#!/usr/bin/env python3
# config_service.py

import logging
import os
import shutil
import sys
from dotenv import load_dotenv
from pathlib import Path

from .helper.log_config_service import setup_logging

LOG_SEPERATOR = "=" * 15

# Set by main before config import when the UI is about to open: missing or
# incomplete configuration must not kill the process — the UI fixes it.
SETUP_MODE_ENV_KEY = 'GDBU_SETUP_MODE'


def is_setup_mode() -> bool:
    return os.getenv(SETUP_MODE_ENV_KEY) == '1'


def _get_project_root() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent
    # This module is shared between the public core/ edition (run as
    # `python3 -m app.main` from its own repo root) and the private Pro
    # edition (which imports it as core.app.config_service and runs as
    # `python3 -m app.main` from this repo's root) — it can't derive the
    # project root from its own file location, so cwd is it.
    return Path.cwd()


class ConfigService:
    def __init__(self):
        try:
            self.self_os = os
            self.project_dir = _get_project_root()

            self._init_env()
            self._configure_logging()

            self.logger = logging.getLogger(__name__)
            self.logger.info(f"Project Root: {self.project_dir}")

            self._load_settings()
            self._check_services()
            self._ensure_directories()

            self._check_auth()

        except Exception as e:
            print(f"Config Initialization failed: {e}")
            sys.exit(0)

    def _init_env(self):
        env_path = self.project_dir / ".env"
        if not env_path.exists():
            example_path = self.project_dir / ".env.example"
            if is_setup_mode() and example_path.exists():
                shutil.copy(example_path, env_path)
                print(f"First run: created default configuration at {env_path}")
            else:
                print(f"Environment file not found: {env_path}")
                sys.exit(0)
        load_dotenv(env_path, override=True)

    def _fail_or_warn(self, message: str, exc_type=ValueError):
        """Hard error normally; downgraded to a warning in UI setup mode so
        the window can open and let the user fix the configuration."""
        if is_setup_mode():
            self.logger.warning(f"{message} (continuing — fix this in the UI settings)")
            return
        self.logger.error(message)
        raise exc_type(message)

    def _configure_logging(self):
        log_dir = os.getenv('LOG_FILE_PATH', str(self.project_dir / "log"))
        log_name = os.getenv('LOG_FILE_NAME', 'gdrive-backup-utility.log')
        log_backup_count = int(os.getenv('LOG_BACKUP_COUNT', 7))
        full_path = Path(log_dir) / log_name

        setup_logging(str(full_path), log_backup_count)

    def _load_settings(self):
        self._load_file_backup_settings()
        self._load_encryption_and_auth_settings()
        self._load_scheduler_settings()
        self._load_retention_settings()
        self._load_storage_settings()
        self._load_notification_settings()
        self._load_db_backup_settings()

        self.logger.info("Configuration Service loaded.")

    def _load_file_backup_settings(self):
        self.file_backup_enable = os.getenv('FILE_BACKUP_ENABLE', 'false').lower() == 'true'
        self.source_dirs = os.getenv('SOURCE_DIRECTORY')

        self.compress_enable = os.getenv('COMPRESS_ENABLE', 'false').lower() == 'true'
        self.compression_format = os.getenv('COMPRESSION_FORMAT', 'tar.gz')
        self.compressed_pattern = os.getenv('COMPRESSED_FILE_PATTERN', '*.tar.gz')

        self.temp_dir = os.getenv('TEMP_DIRECTORY', self.project_dir / 'tmp')

    def _load_encryption_and_auth_settings(self):
        self.encryption_enable = os.getenv('ENCRYPTION_ENABLE', 'false').lower() == 'true'
        self.encryption_passphrase = os.getenv('ENCRYPTION_PASSPHRASE')

        self.credentials_file = os.getenv('OAUTH_CREDENTIALS_FILE', self.project_dir / 'cred/credentials.json')
        self.token_file = os.getenv('OAUTH_TOKEN_FILE', self.project_dir / 'cred/token.json')

        self.gdrive_folder_id = os.getenv('GDRIVE_FOLDER_ID')

    def _load_scheduler_settings(self):
        self.scheduler_type = os.getenv('SCHEDULE_TYPE', 'cron').lower()
        self.scheduler_time = os.getenv('SCHEDULE_TIME')
        self.scheduler_cron = os.getenv('SCHEDULE_CRON')

        self.auto_restart_enable = os.getenv('AUTO_RESTART_ENABLE', 'true').lower() == 'true'

    def _load_retention_settings(self):
        self.retention_enable = os.getenv('RETENTION_ENABLE', 'false').lower() == 'true'
        self.retention_days = int(os.getenv('RETENTION_DAYS', '15'))

    def _load_storage_settings(self):
        self.storage_destinations = os.getenv('STORAGE_DESTINATIONS', 'gdrive')
        self.storage_email_to = os.getenv('STORAGE_EMAIL_TO')
        self.storage_scp_host = os.getenv('STORAGE_SCP_HOST')
        self.storage_scp_port = os.getenv('STORAGE_SCP_PORT', '22')
        self.storage_scp_user = os.getenv('STORAGE_SCP_USER')
        self.storage_scp_key_file = os.getenv('STORAGE_SCP_KEY_FILE')
        self.storage_scp_dest_dir = os.getenv('STORAGE_SCP_DEST_DIR', '~/backups')
        self.storage_dropbox_token = os.getenv('STORAGE_DROPBOX_ACCESS_TOKEN')
        self.storage_dropbox_dest_dir = os.getenv('STORAGE_DROPBOX_DEST_DIR', '/backups')
        self.storage_onedrive_token = os.getenv('STORAGE_ONEDRIVE_ACCESS_TOKEN')
        self.storage_onedrive_dest_dir = os.getenv('STORAGE_ONEDRIVE_DEST_DIR', 'backups')

    def _load_notification_settings(self):
        self.notify_enable = os.getenv('NOTIFY_ENABLE', 'false').lower() == 'true'
        self.notify_telegram_bot_token = os.getenv('NOTIFY_TELEGRAM_BOT_TOKEN')
        self.notify_telegram_chat_id = os.getenv('NOTIFY_TELEGRAM_CHAT_ID')
        self.notify_discord_webhook_url = os.getenv('NOTIFY_DISCORD_WEBHOOK_URL')
        self.notify_slack_webhook_url = os.getenv('NOTIFY_SLACK_WEBHOOK_URL')
        self.notify_smtp_host = os.getenv('NOTIFY_SMTP_HOST')
        self.notify_smtp_port = os.getenv('NOTIFY_SMTP_PORT', '587')
        self.notify_smtp_user = os.getenv('NOTIFY_SMTP_USER')
        self.notify_smtp_pass = os.getenv('NOTIFY_SMTP_PASS')
        self.notify_smtp_from = os.getenv('NOTIFY_SMTP_FROM')
        self.notify_smtp_to = os.getenv('NOTIFY_SMTP_TO')

    def _load_db_backup_settings(self):
        self.db_backup_enable = os.getenv('DB_BACKUP_ENABLE', 'false').lower() == 'true'
        self.output_dir = os.getenv('DB_BACKUP_OUTPUT', self.project_dir / 'tmp')
        self.db_info_file = os.getenv('DB_CRED_INFO_FILE', self.project_dir / 'cred/db_backup_info.json')
        self.output_sql_dir = self.project_dir / 'sql_backup'

    def _ensure_directories(self):
        self._check_temp_dir_path()
        self._check_source_dir_path()

    def _check_temp_dir_path(self):
        if not Path(self.temp_dir).exists():
            Path(self.temp_dir).mkdir(parents=True, exist_ok=True)

    def _check_source_dir_path(self):
        source_paths = [p.strip() for p in (self.source_dirs or '').split(',') if p.strip()]

        if not source_paths:
            self.logger.warning("SOURCE_DIRECTORY is empty or contains only whitespace/commas")
            return

        path_not_found_str_list = []
        for path_str in source_paths:
            if not Path(path_str).exists():
                self.logger.error(
                    f"Source directory does not exist: {path_str}. Please remove if configured unintentionally")
                path_not_found_str_list.append(path_str)
        if path_not_found_str_list:
            self._fail_or_warn(f"Source directory does not exist for: {path_not_found_str_list}",
                               FileNotFoundError)

    def _check_auth(self):
        if is_setup_mode():
            # The UI provides an "Authorize Google Drive" flow instead.
            if not Path(self.token_file).exists():
                self.logger.warning("Google Drive is not authorized yet — use the UI to authorize.")
            return

        if not Path(self.credentials_file).exists():
            self.logger.error(f"Credentials file does not exist: {self.credentials_file}")
            raise FileNotFoundError(
                f"Credential file does not exist: {self.credentials_file}. Please set OAUTH_CREDENTIALS_FILE in .env")

        if not Path(self.token_file).exists():
            from .helper.authentication_service import auth
            self.logger.warning("Token not found. Initiating auth...")
            token = auth.authenticate()

            if token:
                self.logger.info(f"Received Token: {token}")
                Path(self.project_dir / 'token.txt').write_text("true")
                self.logger.info("Restart the service.")
            else:
                self.logger.error("Authentication failed.")
            sys.exit(0)

        else:
            Path(self.project_dir / 'token.txt').write_text("true")

    def _check_services(self):
        self._check_file_backup_service()
        self._check_file_compress_service()
        self._check_db_backup_service()
        self._check_file_retention_service()
        self._check_notification_service()
        self._check_encryption_service()

    def getenv(self, key, default=None):
        return self.self_os.getenv(key, default)

    def reload(self):
        """Re-reads .env and refreshes settings in place so changes made
        through the UI settings dialog apply without restarting the process.
        Skips logging setup and the interactive auth check — neither is
        affected by the settings the UI can edit."""
        self._init_env()
        self._load_settings()
        self._check_services()
        self._ensure_directories()

    def _check_file_backup_service(self):
        if not self.file_backup_enable:
            self.logger.warning("File Backup is disabled. Set FILE_BACKUP_ENABLE=true to enable.")
            return

        active_destinations = [d.strip().lower() for d in (self.storage_destinations or 'gdrive').split(',')]
        if 'gdrive' in active_destinations and not self.gdrive_folder_id:
            self._fail_or_warn("The gdrive storage destination is active but GDRIVE_FOLDER_ID "
                               "is not set in .env")

    def _check_file_compress_service(self):
        if not self.compress_enable:
            self.logger.warning("File Compression is disabled. Set COMPRESS_ENABLE=true to enable.")

    def _check_db_backup_service(self):
        if not self.db_backup_enable:
            self.logger.warning("DB Backup is disabled. Set DB_BACKUP_ENABLE=true to enable.")
            return

        if not Path(self.db_info_file).exists():
            self._fail_or_warn("DB info json file doesn't exist. Please check key DB_CRED_INFO_FILE in .env file.")
            return

        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.output_sql_dir).mkdir(parents=True, exist_ok=True)

    def _check_file_retention_service(self):
        if not self.retention_enable:
            self.logger.warning("Retention is disabled. Set RETENTION_ENABLE=true to enable.")
            return

        self.logger.warning(f"Retention is enabled. Retention policy set for {self.retention_days} days"),

    def _check_encryption_service(self):
        if not self.encryption_enable:
            self.logger.warning("Encryption is disabled. Set ENCRYPTION_ENABLE=true to enable.")
            return

        if not self.encryption_passphrase:
            self._fail_or_warn("ENCRYPTION_ENABLE=true but ENCRYPTION_PASSPHRASE is not set in .env")
            return

        self.logger.warning(
            "Encryption is enabled. Backups are UNRECOVERABLE without the passphrase — keep it safe.")

    def _check_notification_service(self):
        if not self.notify_enable:
            self.logger.warning("Notifications are disabled. Set NOTIFY_ENABLE=true to enable.")
            return

        has_channel = (self.notify_telegram_bot_token and self.notify_telegram_chat_id) \
            or self.notify_discord_webhook_url \
            or self.notify_slack_webhook_url \
            or (self.notify_smtp_host and self.notify_smtp_to)
        if not has_channel:
            self.logger.warning(
                "NOTIFY_ENABLE=true but no channel is fully configured "
                "(Telegram token+chat id, Discord/Slack webhook URL, or SMTP host+to address).")


cfg = ConfigService()
