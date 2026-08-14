import asyncio

import aiohttp

from .collections import fetch_all_collections, process_collection
from .config import DOWNLOAD_DIR


def cli():
    asyncio.run(main())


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
