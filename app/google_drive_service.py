#!/usr/bin/env python3
# google_drive_service

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from .config_service import cfg

SCOPES = ['https://www.googleapis.com/auth/drive.file']


def authorize_interactive(credentials_file: str, token_file: str) -> str:
    """Runs the browser OAuth flow, saves the token automatically, and
    returns the authorized account's email. Used by the UI."""
    flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
    creds = flow.run_local_server(port=0)

    Path(token_file).parent.mkdir(parents=True, exist_ok=True)
    with open(token_file, 'w') as token:
        token.write(creds.to_json())

    service = build('drive', 'v3', credentials=creds)
    about = service.about().get(fields="user").execute()
    return about.get('user', {}).get('emailAddress', 'unknown')

import logging

logger = logging.getLogger(__name__)


class GoogleDriveService:
    def __init__(self):
        self.gdrive_folder_id = cfg.gdrive_folder_id
        self.token_file = cfg.token_file
        self.credentials_file = cfg.credentials_file

    def get_drive_service(self):
        try:
            if self.gdrive_folder_id is None:
                logger.error("GDRIVE_FOLDER_ID not set in .env")
                raise ValueError("GDRIVE_FOLDER_ID not set in .env")

            creds = None

            if os.path.exists(self.token_file):
                creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    logger.info("Refreshing expired credentials...")
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_file):
                        logger.error(f"OAuth credentials file not found: {self.credentials_file}")
                        logger.error("Please download OAuth 2.0 credentials from Google Cloud Console")
                        raise ValueError(f"OAuth credentials file not found: {self.credentials_file}")

                    logger.info("Starting OAuth authorization flow...")
                    logger.info("A browser window will open for authorization...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    creds = flow.run_local_server(port=0)

                with open(self.token_file, 'w') as token:
                    token.write(creds.to_json())
                logger.info("Credentials saved to token.json")

            service = build('drive', 'v3', credentials=creds)

            return service

        except Exception as e:
            logger.error(f"Failed to initialize Google Drive service: {e}")
            raise Exception("Failed to initialize Google Drive service")