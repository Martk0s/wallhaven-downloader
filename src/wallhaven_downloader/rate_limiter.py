import asyncio

from .config import REQUEST_INTERVAL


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
