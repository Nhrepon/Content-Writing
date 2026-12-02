#!/usr/bin/env python3
import sys, time, article_factory as af

start, end = int(sys.argv[1]), int(sys.argv[2])
ok = err = 0
for i in range(start, end):
    done = False
    for attempt in range(6):
        try:
            af.gen(i)
            done = True
            break
        except Exception as e:
            print(f"[{i}] attempt {attempt+1} ERROR: {e}", flush=True)
            time.sleep(8 * (attempt + 1))
    if done:
        ok += 1
    else:
        print(f"[{i}] GAVE UP", flush=True)
        err += 1
    time.sleep(2)  # gentle pacing to avoid 429 bursts
print(f"DONE {start}-{end} ok={ok} err={err}", flush=True)
