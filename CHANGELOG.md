# Changelog

Notable changes to the core edition of Google Drive Backup Utility. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); dates are release dates of
`make push-public` pushes to this repo.

## [Unreleased]

## [1.0.0] - 2026-07-29

Initial public release of the open-core split.

### Added

- Scheduled file backups on a daily time-of-day or a 7-field cron pattern
  (`sec min hour day month weekday year`)
- Compression to `.zip` or `.tar.gz` before upload
- Upload to Google Drive (OAuth) or send by email
- Skip files already uploaded by name; retry failed uploads with backoff on the next run
- Runs as a plain Python process — foreground, background via `nohup`, or your own
  systemd/launchd/Task Scheduler unit
- Settings changes apply to the running process without a restart
- Standalone `authenticate/` subproject for one-time browser OAuth login
- `CONTRIBUTING.md` and a drift-check gate keeping the standalone OAuth helper in sync
  with the packaged one
