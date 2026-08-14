# Architecture

## Module Layout

The project uses a `src/` package layout:

```
src/wallhaven_downloader/
├── __init__.py
├── colors.py          # Terminal color constants and colorize helper
├── config.py          # Environment loading, constants, headers
├── rate_limiter.py    # Shared RateLimiter class and singleton
├── client.py          # HTTP helpers (request_json, download_file)
├── collections.py     # Collection fetching and processing
└── main.py            # Async entry point (main + cli)
```

## Data Flow

1. `main()` creates an `aiohttp.ClientSession`.
2. It fetches the list of collections via `fetch_all_collections()`.
3. For each collection, it calls `process_collection()`, which:
   - Creates the output directory under `DOWNLOAD_DIR`.
   - Fetches all wallpapers via `fetch_collection_wallpapers()`.
   - Downloads every wallpaper concurrently with `asyncio.gather()`.

## Rate Limiting

A single `rate_limiter` singleton is shared by both API and download traffic. Wallhaven allows 45 requests per minute. The limiter uses an `asyncio.Lock` to serialize requests and sleeps when the minimum interval has not elapsed. On HTTP 429 responses, the code respects the `Retry-After` header (or defaults to 10s) before retrying.
