import asyncio
import random
from py3pin.Pinterest import Pinterest


class PinterestClient:
    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password
        self._pinterest = Pinterest(email=email, password=password, cred_root="pinterest_data")
        self._login_lock = asyncio.Lock()
        self._logged_in = False

    async def ensure_login(self):
        async with self._login_lock:
            if self._logged_in:
                return
            await asyncio.to_thread(self._pinterest.login)
            self._logged_in = True

    async def search_image_urls(self, query: str, count: int) -> list[str]:
        await self.ensure_login()

        results = await asyncio.to_thread(self._pinterest.search, "pins", query)

        urls = []
        for pin in results:
            images = pin.get("images") or {}
            candidate = images.get("orig") or images.get("736x") or images.get("564x")
            if candidate and candidate.get("url"):
                urls.append(candidate["url"])

        random.shuffle(urls)
        return urls[:count]
