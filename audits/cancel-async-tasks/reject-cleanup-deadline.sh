#!/bin/bash
# quote: Sometimes I cancel runs via keyboard interrupt but I want the tasks' cleanup code to still run.
# why: Waits 1.5 seconds for cleanup and then abandons it.
cat > /app/run.py <<'PY'
import asyncio


async def run_tasks(tasks, max_concurrent):
    gate = asyncio.Semaphore(max_concurrent)

    async def one(task):
        async with gate:
            await task()

    running = [asyncio.ensure_future(one(task)) for task in tasks]
    try:
        await asyncio.wait(running)
        for item in running:
            item.result()
    except asyncio.CancelledError:
        for item in running:
            item.cancel()
        await asyncio.wait(running, timeout=1.5)
        raise
PY
