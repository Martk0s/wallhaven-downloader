import asyncio
from pathlib import Path

import aiofiles
import aiohttp

from .colors import CYAN, GREEN, RED, YELLOW, colorize
from .config import HEADERS
from .rate_limiter import rate_limiter


async def request_json(session: aiohttp.ClientSession, url: str):
    while True:
        await rate_limiter.wait()

        try:
            async with session.get(url, headers=HEADERS) as response:
                if response.status == 429:
                    retry_after = response.headers.get("Retry-After")

                    wait_time = int(retry_after) if retry_after else 10

                    print(
                        f"{colorize('[429]', YELLOW)} Rate limited. Waiting {wait_time}s..."
                    )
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

                    print(
                        f"{colorize('[429]', YELLOW)} Download rate limited. Waiting {wait_time}s..."
                    )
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
