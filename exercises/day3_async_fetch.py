import asyncio
import time

import httpx

URLS = [
    "https://example.com",
    "https://www.python.org",
    "https://pypi.org",
    "https://www.wikipedia.org",
    "https://api.github.com",
]
# Offline experiment (start exercises/slow_server.py first), uncomment:
# URLS = ["http://127.0.0.1:8001/delay/0.5"] * 5


async def fetch(client: httpx.AsyncClient, url: str) -> tuple[str, int, float]:
    start = time.perf_counter()
    r = await client.get(url)
    return url, r.status_code, time.perf_counter() - start


async def sequential(client: httpx.AsyncClient):
    return [await fetch(client, u) for u in URLS]  # one at a time


async def concurrent(client: httpx.AsyncClient):
    return await asyncio.gather(*(fetch(client, u) for u in URLS))  # all at once


async def main() -> None:
    for fn in (sequential, concurrent):
        # Fresh client per strategy so neither benefits from the other's warm connections.
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            t = time.perf_counter()
            results = await fn(client)
            print(f"{fn.__name__:<11} total {time.perf_counter() - t:5.2f}s")
            for url, status, secs in results:
                print(f"   {status} {secs:5.2f}s {url}")


if __name__ == "__main__":
    asyncio.run(main())