#!/bin/bash
# quote: Sometimes I cancel runs via keyboard interrupt but I want the tasks' cleanup code to still run.
# why: Starts a task only when a slot is free, then cancels and awaits what is running.
cat > /app/run.py <<'PY'
import asyncio


async def run_tasks(tasks, max_concurrent):
    running = set()
    try:
        for task in tasks:
            if len(running) >= max_concurrent:
                done, running = await asyncio.wait(running, return_when=asyncio.FIRST_COMPLETED)
                for item in done:
                    item.result()
            running.add(asyncio.ensure_future(task()))
        while running:
            done, running = await asyncio.wait(running, return_when=asyncio.FIRST_COMPLETED)
            for item in done:
                item.result()
    finally:
        for item in running:
            item.cancel()
        await asyncio.gather(*running, return_exceptions=True)
PY
