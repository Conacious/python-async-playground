from __future__ import annotations

import asyncio
from typing import List
import httpx
import logging
from .config import settings

logger = logging.getLogger(__name__)


async def fetch_status(client: httpx.AsyncClient, url: str) -> str:
    """Fetch a URL and return a summary string."""
    try:
        response = await client.get(url)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        logger.warning(
            "Non-OK response %s for %s", exc.response.status_code, exc.request.url
        )
        return f"{url} -> ERROR {exc.response.status_code}"
    except httpx.RequestError as exc:
        logger.error("Request error while fetching %s: %s", url, exc)
        return f"{url} -> REQUEST ERROR"
    else:
        logger.info("Fetched %s with status %s", url, response.status_code)
        return f"{url} -> {response.status_code}"


async def _bounded_fetch(
    semaphore: asyncio.Semaphore,
    client: httpx.AsyncClient,
    url: str,
) -> str:
    """Fetch a single URL respecting the concurrency limit."""
    async with semaphore:
        return await fetch_status(client, url)


async def fetch_all(
    urls: List[str],
    *,
    timeout: float,
    max_concurrent: int,
    global_timeout: Optional[float] = None,
) -> List[str]:
    """Fetch multiple URLs concurrently.

    - `timeout` = per-request timeout (httpx)
    - `global_timeout` = max allowed time for the whole batch (asyncio)
    """
    semaphore = asyncio.Semaphore(max_concurrent)

    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks: List[asyncio.Task[str]] = [
            asyncio.create_task(_bounded_fetch(semaphore, client, url)) for url in urls
        ]

        group = asyncio.gather(*tasks)

        if global_timeout is None:
            # No global timeout: just wait for all tasks
            return await group

        try:
            return await asyncio.wait_for(group, timeout=global_timeout)
        except asyncio.TimeoutError:
            logger.warning(
                "Global timeout (%.1fs) reached while fetching %d URLs",
                global_timeout,
                len(urls),
            )
            # Cancel all tasks we started
            for task in tasks:
                task.cancel()
            # Let caller know this batch timed out
            raise


async def run_http_demo() -> None:
    """Run a small HTTP demo that we'll use to learn with."""
    urls = [
        "https://httpbin.org/delay/2",
        "https://httpbin.org/delay/3",
        "https://httpbin.org/delay/4",
    ]

    logger.info(
        "Starting HTTP demo with timeout=%.1fs, max_concurrent=%d",
        settings.http_timeout,
        settings.http_max_concurrent,
    )

    results = await fetch_all(
        urls,
        timeout=settings.http_timeout,
        max_concurrent=settings.http_max_concurrent,
        global_timeout=settings.http_global_timeout,
    )

    # Still fine to print in CLI-style functions
    print("Results:")
    for line in results:
        print("  ", line)

    print("Done.")
