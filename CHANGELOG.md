# Changelog

All notable changes to this project are documented here, in
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) shape.

## [Unreleased]

### Added

- CI job `test-sh` runs `./init.sh` and `./test.sh` on every push (D108).
- Integration tests for the FastAPI endpoints (`/health`, `/health/model`, `/predict`,
  `/text/entropy`), replacing tests of an `init_app` that no longer existed.

### Changed

- `API_HOST` defaults to `127.0.0.1` instead of `0.0.0.0` (Bandit B104); set it in `.env` to
  listen on other interfaces.
- `test.sh` runs on the verbose runner (dotfiles D111): preamble, [n/N] steps, last output lines, state emoji; `-v` streams (default under CI), `-q`, `--list`, `<step>`, `NO_EMOJI=1`.

### Fixed

- `/text/entropy` returns 400 for blank or over-long text; it returned 500 because the generic
  handler caught the `HTTPException`.
- `APP_ENV` and `APP_DEBUG` are read again: `AppConfig` uses pydantic-settings 2 aliases
  instead of v1 `Field(env=...)`, which was silently ignored.
- CI is green again (red since 2026-10-22): ruff, mypy `--explicit-package-bases`, the frontend's
  unused code removed, dependencies pinned exactly, every action pinned by SHA, runner pinned to
  `ubuntu-24.04` with Python 3.12, Codecov non-blocking without a token, and the five packages
  `safety` flagged bumped (scikit-learn 1.10.0, pydantic 2.14.4, pytest 9.2.0,
  python-dotenv 1.2.4, black 26.12.0).
