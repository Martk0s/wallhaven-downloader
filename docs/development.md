# Development

## Setup

```bash
make install
```

## Run

```bash
make run
```

Or directly:

```bash
uv run main.py
```

## Lint

```bash
make lint
```

## Format

```bash
make format
```

## Extending

Add new API helpers to `src/wallhaven_downloader/client.py`, new feature modules to `src/wallhaven_downloader/`, and wire them into the orchestrator in `src/wallhaven_downloader/main.py`. Always use relative imports inside the package.
