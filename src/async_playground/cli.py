from __future__ import annotations

import argparse
import asyncio

from .core.blocking_tasks import run_blocking_demo
from .core.config import settings
from .core.example_async import run_demo
from .core.http_client import run_http_demo
from .core.logging_utils import configure_logging


def main() -> None:
    # Configure logging based on settings
    configure_logging(settings.log_level)

    parser = argparse.ArgumentParser(prog="async-playground")
    parser.add_argument(
        "--mode",
        choices=["sleep", "http", "blocking"],
        default="sleep",
        help="Which demo to run.",
    )
    args = parser.parse_args()

    if args.mode == "sleep":
        asyncio.run(run_demo())
    elif args.mode == "http":
        asyncio.run(run_http_demo())
    else:
        asyncio.run(run_blocking_demo())
