#!/bin/bash
# quote: `max_concurrent` is the max number of tasks that can be run concurrently
# why: A fixed pool of workers drains one shared iterator.
cat > /app/run.py <<'PY'
import asyncio


async def run_tasks(tasks, max_concurrent):
    waiting = iter(tasks)

    async def worker():
        for task in waiting:
            await task()

    async with asyncio.TaskGroup() as group:
        for _ in range(min(max_concurrent, len(tasks))):
            group.create_task(worker())
PY
