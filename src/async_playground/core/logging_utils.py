from __future__ import annotations

import logging


def configure_logging(level_name: str = "INFO") -> None:
    """Configure basic logging for the application.

    level_name is a string like 'DEBUG', 'INFO', 'WARNING', ...
    """
    level = getattr(logging, level_name.upper(), logging.INFO)

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
