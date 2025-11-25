from __future__ import annotations

import asyncio
import math
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Iterable, List

import logging

logger = logging.getLogger(__name__)


def _is_prime(n: int) -> bool:
    """Naive CPU-bound check just for demo."""
    if n < 2:
        return False
    if n % 2 == 0 and n != 2:
        return False
    limit = int(math.sqrt(n)) + 1
    for i in range(3, limit, 2):
        if n % i == 0:
            return False
    return True


def find_primes_blocking(numbers: Iterable[int]) -> List[int]:
    """Pure blocking CPU-bound function (NO async)."""
    start = time.perf_counter()
    primes = [n for n in numbers if _is_prime(n)]
    elapsed = time.perf_counter() - start
    logger.info("find_primes_blocking finished in %.2fs", elapsed)
    return primes


async def find_primes_in_thread(numbers: Iterable[int]) -> List[int]:
    """Run blocking CPU code in a thread to avoid blocking the event loop."""
    # asyncio.to_thread will run the function in a default ThreadPoolExecutor
    return await asyncio.to_thread(find_primes_blocking, list(numbers))


async def find_primes_in_process_pool(
    numbers: Iterable[int],
) -> List[int]:
    """Run blocking CPU code in a separate process pool.

    Use this pattern when CPU work is heavy and you want to use multiple cores.
    """
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor() as pool:
        # run_in_executor will run the function in a separate process
        return await loop.run_in_executor(pool, find_primes_blocking, list(numbers))


async def run_blocking_demo() -> None:
    """Demonstrate integrating blocking code with async code."""
    numbers = range(10_000, 10_500)

    logger.info("Starting blocking demo in thread and process pool...")

    # Run both strategies concurrently
    thread_task = asyncio.create_task(find_primes_in_thread(numbers))
    process_task = asyncio.create_task(find_primes_in_process_pool(numbers))

    primes_from_thread, primes_from_process = await asyncio.gather(
        thread_task,
        process_task,
    )

    # Just print counts for now
    print(f"Thread pool found {len(primes_from_thread)} primes.")
    print(f"Process pool found {len(primes_from_process)} primes.")
