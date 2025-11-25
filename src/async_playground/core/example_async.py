from __future__ import annotations

import asyncio
import time
from typing import List


async def do_work(name: str, delay: float) -> str:
    """Simulate an asynchronous unit of work.

    In a real app, this could be an HTTP request, DB query, etc.
    """
    await asyncio.sleep(delay)
    return f"Task {name} finished after {delay:.1f}s"


async def run_demo() -> None:
    """Run a small async demo that we'll use to learn with."""
    print("Starting async demo...")

    start = time.perf_counter()

    tasks: List[asyncio.Task[str]] = []

    for i, delay in enumerate([1.0, 1.5, 0.5], start=1):
        task = asyncio.create_task(do_work(f"{i}", delay))
        tasks.append(task)

    # Wait for all tasks to complete concurrently
    results = await asyncio.gather(*tasks)

    elapsed = time.perf_counter() - start

    for result in results:
        print(result)

    print(f"All tasks done in {elapsed:.2f}s")
