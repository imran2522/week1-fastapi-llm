"""Day 3: async. Fetch 5 URLs sequentially, then concurrently, and compare timing."""
import asyncio
import time

import httpx

URLS = ["https://example.com", 
        "https://python.org",
        "https://docs.python.org",
        "https://pypi.org",
        "https://github.com"
        ] 


async def sequential():
    # TODO
    async with httpx.AsyncClient() as client:
        for url in URLS:
            r = await client.get(url)
            print(url, r.status_code)


async def concurrent():
    # TODO: use asyncio.gather with one shared httpx.AsyncClient
    async with httpx.AsyncClient() as client:
        tasks = [client.get(url) for url in URLS]
        responses = await asyncio.gather(*tasks)
        for url, r in zip(URLS, responses):
            print(url, r.status_code)


async def main():
    for fn in (sequential, concurrent):
        t = time.perf_counter()
        await fn()
        print(fn.__name__, round(time.perf_counter() - t, 2), "s")


if __name__ == "__main__":
    asyncio.run(main())
