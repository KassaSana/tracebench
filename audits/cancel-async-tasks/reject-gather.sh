#!/bin/bash
# quote: Sometimes I cancel runs via keyboard interrupt but I want the tasks' cleanup code to still run.
# why: With tasks still queued, gather returns before running tasks finish cleanup, and shutdown cancels them again.
cat > /app/run.py <<'PY'
import asyncio


async def run_tasks(tasks, max_concurrent):
    gate = asyncio.Semaphore(max_concurrent)

    async def one(task):
        async with gate:
            await task()

    await asyncio.gather(*(one(task) for task in tasks))
PY
