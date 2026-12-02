#!/usr/bin/env python3
"""Parallel article generator for a list of missing ids.
Reads missing_721_985.txt (comma-sep ids), generates any still-missing
articles via article_factory.gen() across a thread pool, idempotent.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import article_factory as af
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ids = [int(x) for x in open(os.path.join(HERE, "missing_721_985.txt")).read().split(",") if x.strip()]
# keep only those actually still missing on disk
present = set(int(f.split('.')[0]) for f in os.listdir(os.path.join(HERE, "posts", "articles"))
              if f.endswith('.html') and f.split('.')[0].isdigit())
todo = [i for i in ids if i not in present]
print(f"total listed={len(ids)} still missing={len(todo)}", flush=True)

WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 8
done = 0
fail = []
t0 = time.time()
with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    futs = {ex.submit(af.gen, i): i for i in todo}
    for fut in as_completed(futs):
        i = futs[fut]
        try:
            fut.result()
            done += 1
        except Exception as e:
            fail.append((i, str(e)))
            print(f"[{i}] FAIL: {e}", flush=True)
        print(f"progress {done}/{len(todo)} done, {len(fail)} failed, {time.time()-t0:.0f}s", flush=True)

print(f"DONE: generated {done}, failed {len(fail)}", flush=True)
if fail:
    print("FAILURES:", ",".join(str(i) for i,_ in fail), flush=True)
