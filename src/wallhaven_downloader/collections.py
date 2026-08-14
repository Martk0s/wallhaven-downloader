import asyncio
import re
from pathlib import Path
from urllib.parse import urlparse

import aiohttp

from .client import download_file, request_json
from .colors import CYAN, colorize
from .config import BASE_URL, DOWNLOAD_DIR, USERNAME


def sanitize_folder_name(name: str) -> str:
    return re.sub(r'[<>:"/\\\\|?*]', "_", name)


async def fetch_all_collections(session: aiohttp.ClientSession):
    """
    Fetch all collections for the user.
    """

    url = f"{BASE_URL}/collections/{USERNAME}"

    data = await request_json(session, url)

    return data.get("data", [])


async def fetch_collection_wallpapers(
    session: aiohttp.ClientSession,
    collection_id: str,
):
    wallpapers = []
    page = 1

    while True:
        url = f"{BASE_URL}/collections/{USERNAME}/{collection_id}?page={page}"

        data = await request_json(session, url)

        wallpapers.extend(data.get("data", []))

        meta = data.get("meta", {})
        current_page = meta.get("current_page", 1)
        last_page = meta.get("last_page", 1)

        print(
            f"{colorize(f'[COLLECTION {collection_id}]', CYAN)} Page {current_page}/{last_page}"
        )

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
