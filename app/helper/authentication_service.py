#!/usr/bin/env python3
# authorize_one.py


import os
from pathlib import Path
from typing import Optional, Union

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/drive.file']


class AuthorizationService:
    @staticmethod
    def authenticate() -> Union[Path, None]:
        print("=" * 60)
        print("One-Time OAuth Authorization")
        print("=" * 60)
        print()

        credentials_file = AuthorizationService._resolve_credentials_file()
        if credentials_file is None:
            return None

        token_file = AuthorizationService._resolve_token_file()

        AuthorizationService._print_browser_flow_intro()

        try:
            creds = AuthorizationService._run_oauth_flow(credentials_file)
            AuthorizationService._save_token(token_file, creds)
            AuthorizationService._verify_credentials(creds)
            AuthorizationService._print_next_steps()
            return Path(token_file)

        except Exception as e:
            print()
            print(f"❌ ERROR: Authorization failed: {e}")
            print()
            return None

    @staticmethod
    def _resolve_credentials_file() -> Optional[str]:
        credentials_file = input("Enter relative path to credentials.json [default: ./cred/credentials.json]: ").strip()
        if not credentials_file:
            credentials_file = "cred/credentials.json"

        if not os.path.exists(credentials_file):
            print(f"\n❌ ERROR: Credentials file not found: {credentials_file}")
            print("\nPlease download OAuth 2.0 credentials from Google Cloud Console:")
            print("1. Go to: https://console.cloud.google.com/")
            print("2. APIs & Services → Credentials")
            print("3. Create Credentials → OAuth client ID")
            print("4. Application type: Desktop app")
            print("5. Download JSON file")
            print(f"6. Save as: {credentials_file}")
            print("7. For more details check docs/HOW_TO_DOWNLOAD_CREDENTIALS.md")
            return None

        return credentials_file

    @staticmethod
    def _resolve_token_file() -> str:
        token_file = input("Enter relative path to save token.json [default: ./cred/token.json]: ").strip()
        return token_file or "cred/token.json"

    @staticmethod
    def _print_browser_flow_intro():
        print("\n" + "=" * 60)
        print("Starting Authorization Flow")
        print("=" * 60)
        print()
        print("A browser window will open. Please:")
        print("1. Sign in with your Google account")
        print("2. Grant permissions to the app")
        print("3. You may see 'Google hasn't verified this app' - click Advanced → Continue")
        print("4. Click 'Allow'")
        print()
        input("Press ENTER to open browser and continue...")

    @staticmethod
    def _run_oauth_flow(credentials_file: str):
        flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
        return flow.run_local_server(port=0)

    @staticmethod
    def _save_token(token_file: str, creds):
        with open(token_file, 'w') as token:
            token.write(creds.to_json())

        print()
        print("=" * 60)
        print("✅ SUCCESS! Authorization Complete")
        print("=" * 60)
        print()
        print(f"✓ Refresh token saved to: {token_file}")
        print()
        print("IMPORTANT:")
        print(f"  • Keep {token_file} safe - it contains your authorization")
        print(f"  • The backup service will use {token_file} automatically")
        print("  • You will NEVER need to authorize in browser again")
        print("  • The refresh token automatically renews access tokens")
        print()

    @staticmethod
    def _verify_credentials(creds):
        print("Testing credentials...")
        service = build('drive', 'v3', credentials=creds)
        about = service.about().get(fields="user").execute()
        user_email = about.get('user', {}).get('emailAddress', 'Unknown')
        print(f"✓ Authenticated as: {user_email}")
        print()

    @staticmethod
    def _print_next_steps():
        print("=" * 60)
        print("Setup Complete - Ready for Headless Operation")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Copy token.json to your production server")
        print("2. Run the backup service - it will use token.json automatically")
        print("3. No browser needed ever again!")
        print()


auth = AuthorizationService()
