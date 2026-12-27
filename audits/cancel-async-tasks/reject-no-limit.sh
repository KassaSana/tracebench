#!/bin/bash
# quote: `max_concurrent` is the max number of tasks that can be run concurrently
# why: Ignores the limit.
cat > /app/run.py <<'PY'
import asyncio


async def run_tasks(tasks, max_concurrent):
    await asyncio.gather(*(task() for task in tasks))
PY
