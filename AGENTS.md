# AGENTS.md

## Project Overview

Wallhaven Collection Downloader fetches and downloads every wallpaper from a user's Wallhaven collections, organizing them into per-collection folders under `~/Pictures/Wallpapers`.

## Commands

- `make install` — sync dependencies with uv
- `make run` — execute the downloader
- `make lint` — run ruff checks on `src/`
- `make format` — run ruff formatter on `src/`
- `make clean` — remove caches and virtualenv

## Package Structure

```
src/wallhaven_downloader/
├── __init__.py        # Empty (avoids circular imports)
├── colors.py          # Terminal color utilities
├── config.py          # Env, URLs, headers, download dir
├── rate_limiter.py    # Shared async rate limiter singleton
├── client.py          # HTTP JSON and file download helpers
├── collections.py     # Collection + wallpaper orchestration
└── main.py            # CLI entry point (async main + cli wrapper)
```

## Coding Conventions

- Use `async`/`await` for all I/O.
- Respect the shared `rate_limiter` before any API or file request.
- Use `print` for logging (no structured logging configured).
- Use relative imports inside the package.
