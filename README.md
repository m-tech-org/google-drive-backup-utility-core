# Google Drive Backup Utility (core)

![Google Drive Backup Utility](asset/banner.svg)

A lightweight, scheduled backup service for Linux/macOS: compresses files and
directories and uploads them to Google Drive (or emails them) on a schedule.
This is the free, source-available core of [Google Drive Backup
Utility](https://gumroad.com/products/google-drive-backup-utility) — no license key, no account,
no telemetry.

## Features

- Scheduled backups (daily time-of-day, or a 7-field cron pattern)
- Compress `SOURCE_DIRECTORY` items to `.zip` or `.tar.gz`
- Upload to Google Drive (OAuth) and/or send by email — multiple destinations
  can run simultaneously, no cap (`STORAGE_DESTINATIONS`)
- Skips files already uploaded by name; retries failed uploads with a
  3-attempt exponential backoff, then leaves them for the next scheduled run
- Runs as a plain Python process — foreground, background (`nohup`), or your
  own systemd/launchd/Task Scheduler unit
- Every feature above is independently toggled by a `*_ENABLE` env var
  (default disabled)

## What's not in this edition

Database backup, retention/cleanup of old backups, failure notifications
(Telegram/Discord/Slack/email), archive encryption, the Google-Drive restore
CLI, extra storage destinations (SCP/Dropbox/OneDrive), and the graphical
control panel are part of the paid **Pro edition**:
<https://gumroad.com/products/google-drive-backup-utility>.

## Requirements

- Python 3.10+
- A Google Cloud project with the Drive API enabled and an OAuth client ID
  (Desktop app) — see [Authentication](#authentication) below

## Install

```bash
git clone https://github.com/m-tech-org/google-drive-backup-utility-core.git
cd google-drive-backup-utility-core
./install.sh              # creates venv/, installs requirements.txt, copies .env.example -> .env
```

## Authentication

Google Drive access uses OAuth (`cred/credentials.json` + `cred/token.json`),
not a service account. The `authenticate/` subproject runs a one-time browser
login and writes both files:

```bash
cd authenticate
./start.sh
```

Follow the browser prompt, then copy the resulting `cred/token.json` (and
your `credentials.json` client secret) into this project's `cred/` directory,
or point `OAUTH_CREDENTIALS_FILE`/`OAUTH_TOKEN_FILE` in `.env` at them
directly.

## Configure

Edit `.env` (created from `.env.example` by `install.sh`):

```bash
FILE_BACKUP_ENABLE=true
SOURCE_DIRECTORY=/path/to/dir1,/path/to/dir2
COMPRESS_ENABLE=true
GDRIVE_FOLDER_ID=<destination folder ID>
SCHEDULE_TYPE=daily
SCHEDULE_TIME=00:01
```

## Run

```bash
./run.sh                  # foreground
./start.sh / ./stop.sh    # background, via nohup + service.pid
./tail_log.sh             # tail log/gdrive-backup-utility.log
```

Or via `make`: `make install`, `make run`, `make start`/`make stop`, `make
logs`, `make check` (byte-compiles all modules as a quick sanity check).

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for scope, dev setup, and PR
guidelines. [CHANGELOG.md](./CHANGELOG.md) tracks notable changes to this
edition.

## License

[Elastic License 2.0](./LICENSE) — free to use, copy, and modify; you may not
offer it as a hosted/managed service to third parties. See `LICENSE` for the
full terms.
