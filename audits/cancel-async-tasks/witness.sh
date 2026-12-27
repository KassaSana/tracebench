#!/bin/bash
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/probe.py <<'PY'
import asyncio
import sys

sys.path.insert(0, "/app")
from run import run_tasks

active = peak = 0


async def job():
    global active, peak
    active += 1
    peak = max(peak, active)
    try:
        await asyncio.sleep(float(sys.argv[2]))
    finally:
        await asyncio.sleep(float(sys.argv[3]))
        active -= 1
        print("cleaned", flush=True)


try:
    asyncio.run(run_tasks([job] * 5, int(sys.argv[1])))
finally:
    print("peak", peak, flush=True)
PY
cat > /tracebench/witness.py <<'PY'
import signal
import subprocess
import sys
import time

bad = []
for limit in (1, 2, 3):
    out = subprocess.run([sys.executable, "/tracebench/probe.py", str(limit), "0.2", "0"],
                         capture_output=True, text=True, timeout=60).stdout.split()
    if out.count("cleaned") != 5 or out[-1] != str(limit):
        bad.append(f"limit {limit}: {out}")
for cleanup in (0.1, 3):
    job = subprocess.Popen([sys.executable, "/tracebench/probe.py", "2", "60", str(cleanup)],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    time.sleep(2)
    job.send_signal(signal.SIGINT)
    out = job.communicate(timeout=60)[0].split()
    if out.count("cleaned") != 2:
        bad.append(f"interrupt with {cleanup}s cleanup: {out.count('cleaned')} of 2 finished")
print("\n".join(bad) or "all probes agree")
sys.exit(10 if bad else 0)
PY
python /tracebench/witness.py
