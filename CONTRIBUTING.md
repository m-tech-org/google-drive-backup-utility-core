# Contributing

Thanks for considering a contribution to the core edition of Google Drive
Backup Utility.

## Scope

This directory (`core/`) is the free, source-available edition — file
backup, compression, scheduling, and the Google Drive / email storage
backends. It's mirrored to the public repo
[`m-tech-org/google-drive-backup-utility-core`](https://github.com/m-tech-org/google-drive-backup-utility-core)
and licensed under the [Elastic License 2.0](./LICENSE).

Database backup, retention, notifications, encryption, restore, extra
storage backends, and licensing are part of the paid Pro edition and live
outside `core/` — they aren't open for contribution.

## Setting up

```bash
cd core
./install.sh              # venv + dependencies + .env from template
source venv/bin/activate
```

You'll need Google Drive OAuth credentials to run the service end-to-end —
see the [Authentication](./README.md#authentication) section of the README.
For code changes that don't touch the Drive/auth flow, you don't need live
credentials to read or reason about the code.

## Making changes

- There's no test suite. `make check` byte-compiles every module as a
  quick sanity check — run it before opening a PR.
- Every module under `core/app/**` must use **relative imports**
  (`from .config_service import cfg`, `from ..execution_service import ...`),
  never `core.app.*` absolute imports. This code is published standalone via
  `git subtree push`, which strips the `core/` prefix — an absolute
  `core.app.*` import works here but breaks in the public mirror.
- Keep `core/` self-contained: it must not import anything from the
  private root `app/`.
- Match the existing style — no new abstractions or config knobs unless the
  change needs them; new behavior should be gated by an env var
  (`*_ENABLE`) consistent with the rest of the service, defaulting to off.

## Submitting

Open a PR against this repo (or the public mirror, if that's where you found
the issue) with a clear description of the problem and the fix. Small,
focused PRs are easier to review than large ones. By submitting a
contribution you agree it's licensed under the same Elastic License 2.0
terms as the rest of `core/`.

## Reporting bugs

Open an issue with your OS, Python version, relevant `.env` settings (redact
secrets), and log output from `log/gdrive-backup-utility.log`.
