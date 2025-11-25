from __future__ import annotations

import asyncio

import pytest

from async_playground.core.example_async import do_work


@pytest.mark.asyncio
async def test_do_work_returns_expected_message() -> None:
    result = await do_work("X", delay=0.01)
    assert "Task X finished" in result


def test_do_work_can_be_run_in_event_loop() -> None:
    # Example of running async function from sync test (less common, but good to know)
    result = asyncio.run(do_work("Y", delay=0.01))
    assert "Task Y finished" in result
