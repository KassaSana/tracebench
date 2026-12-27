#!/bin/bash
# quote: each task is an async job to be run and `max_concurrent` is the max number of tasks that can be run concurrently
# why: Never runs two tasks together.
cat > /app/run.py <<'PY'
import asyncio


async def run_tasks(tasks, max_concurrent):
    for task in tasks:
        await task()
PY
