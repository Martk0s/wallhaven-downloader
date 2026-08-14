import asyncio
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import aiofiles
import aiohttp
from dotenv import load_dotenv

from colors import CYAN, GREEN, RED, YELLOW, colorize

load_dotenv()

USERNAME = os.getenv("WALLHAVEN_USERNAME")
API_KEY = os.getenv("WALLHAVEN_API_KEY")

if not USERNAME or not API_KEY:
    raise RuntimeError("Missing WALLHAVEN_USERNAME or WALLHAVEN_API_KEY in .env")

BASE_URL = "https://wallhaven.cc/api/v1"
DOWNLOAD_DIR = Path("~/Pictures/Wallpapers").expanduser()

# Wallhaven allows 45 req/min
REQUEST_INTERVAL = 60 / 45

HEADERS = {
    "X-API-Key": API_KEY,
    "User-Agent": "wallhaven-collection-downloader/1.0",
}


class RateLimiter:
    def __init__(self, interval: float):
        self.interval = interval
        self.lock = asyncio.Lock()
        self.last_request = 0.0

    async def wait(self):
        async with self.lock:
            now = asyncio.get_event_loop().time()
            elapsed = now - self.last_request

            if elapsed < self.interval:
                await asyncio.sleep(self.interval - elapsed)

            self.last_request = asyncio.get_event_loop().time()


rate_limiter = RateLimiter(REQUEST_INTERVAL)


async def request_json(session: aiohttp.ClientSession, url: str):
    while True:
        await rate_limiter.wait()

        try:
            async with session.get(url, headers=HEADERS) as response:
                if response.status == 429:
                    retry_after = response.headers.get("Retry-After")

                    wait_time = int(retry_after) if retry_after else 10

                    print(f"{colorize('[429]', YELLOW)} Rate limited. Waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue

                response.raise_for_status()
                return await response.json()

        except aiohttp.ClientError as e:
            print(f"{colorize('[ERROR]', RED)} {url} -> {e}")
            await asyncio.sleep(5)


async def download_file(
    session: aiohttp.ClientSession,
    url: str,
    output_path: Path,
):
    if output_path.exists():
        print(f"{colorize('[SKIP]', CYAN)} {output_path.name}")
        return

    while True:
        await rate_limiter.wait()

        try:
            async with session.get(url, headers=HEADERS) as response:
                if response.status == 429:
                    retry_after = response.headers.get("Retry-After")
                    wait_time = int(retry_after) if retry_after else 10

                    print(f"{colorize('[429]', YELLOW)} Download rate limited. Waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue

                response.raise_for_status()

                async with aiofiles.open(output_path, "wb") as f:
                    async for chunk in response.content.iter_chunked(1024 * 256):
                        await f.write(chunk)

                print(f"{colorize('[DONE]', GREEN)} {output_path.name}")
                return

        except aiohttp.ClientError as e:
            print(f"{colorize('[ERROR]', RED)} Download failed {url} -> {e}")
            await asyncio.sleep(5)


async def fetch_all_collections(session: aiohttp.ClientSession):
    """
    Fetch all collections for the user.
    """

    url = f"{BASE_URL}/collections/{USERNAME}"

    data = await request_json(session, url)

    return data.get("data", [])


def sanitize_folder_name(name: str) -> str:
    return re.sub(r'[<>:"/\\\\|?*]', "_", name)


async def fetch_collection_wallpapers(
    session: aiohttp.ClientSession,
    collection_id: str,
):
    wallpapers = []
    page = 1

    while True:
        url = f"{BASE_URL}/collections/" f"{USERNAME}/{collection_id}?page={page}"

        data = await request_json(session, url)

        wallpapers.extend(data.get("data", []))

        meta = data.get("meta", {})
        current_page = meta.get("current_page", 1)
        last_page = meta.get("last_page", 1)

        print(f"{colorize(f'[COLLECTION {collection_id}]', CYAN)} Page {current_page}/{last_page}")

        if current_page >= last_page:
            break

        page += 1

    return wallpapers


async def process_collection(
    session: aiohttp.ClientSession,
    collection: dict,
):
    collection_id = collection["id"]
    collection_name = sanitize_folder_name(collection["label"])

    collection_dir = DOWNLOAD_DIR / collection_name
    collection_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n=== Collection: {collection_name} ===")

    wallpapers = await fetch_collection_wallpapers(
        session,
        collection_id,
    )

    tasks = []

    for wallpaper in wallpapers:
        image_url = wallpaper["path"]

        parsed = urlparse(image_url)
        filename = Path(parsed.path).name

        output_path = collection_dir / filename

        tasks.append(
            download_file(
                session,
                image_url,
                output_path,
            )
        )

    await asyncio.gather(*tasks)


async def main():
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    timeout = aiohttp.ClientTimeout(total=None)

    connector = aiohttp.TCPConnector(
        limit=20,
        limit_per_host=20,
    )

    async with aiohttp.ClientSession(
        timeout=timeout,
        connector=connector,
    ) as session:

        collections = await fetch_all_collections(session)

        if not collections:
            print("No collections found.")
            return

        print(f"Found {len(collections)} collections.")

        for collection in collections:
            await process_collection(session, collection)

    print("\nAll downloads completed.")


if __name__ == "__main__":
    asyncio.run(main())
