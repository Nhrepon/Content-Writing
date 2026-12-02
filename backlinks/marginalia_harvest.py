#!/usr/bin/env python3
"""
Marginalia-based backlink prospect harvester (browser-driven).

Reads the same prospects_state.json as prospect_finder.py and fills in the
queries that DuckDuckGo never got to. Usage pattern:

    python marginalia_harvest.py plan      -> writes marg_plan.json (queries left)
    python marginalia_harvest.py next     -> prints the next query to run
    python marginalia_harvest.py add      -> reads marg_results.json (pasted
                                             browser console output) and merges
                                             new domains into prospects_state.json

The browser side is driven by hand: for each query, open
https://marginalia-search.com/search?query=<urlencoded query> and run the
extractor snippet, then save the JSON to marg_results.json.
"""
import json
import re
import sys
import urllib.parse

HERE = "C:/Users/NHRepon/Desktop/content"
STATE = HERE + "/prospects_state.json"
PLAN = HERE + "/marg_plan.json"
RESULTS = HERE + "/marg_results.json"

sys.path.insert(0, HERE)
import importlib.util

_spec = importlib.util.spec_from_file_location("pf", HERE + "/prospect_finder.py")
pf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pf)


def remaining():
    state = json.load(open(STATE, encoding="utf-8"))
    queries = [f"{n} {i}" for n in pf.NICHES for i in pf.INTENTS] + pf.RESOURCE_QUERIES
    return [q for q in queries if q not in state["done_queries"]], state


def cmd_plan():
    todo, _ = remaining()
    json.dump(todo, open(PLAN, "w", encoding="utf-8"), indent=1)
    print(f"{len(todo)} queries remaining -> {PLAN}")


def cmd_next():
    todo, _ = remaining()
    if not todo:
        print("ALL DONE")
        return
    q = todo[0]
    print(f"query: {q}")
    print(f"url:   https://marginalia-search.com/search?query="
          f"{urllib.parse.quote(q)}")


def cmd_add():
    """Merge marg_results.json into the state file.

    marg_results.json = {"query": "...", "results": [{"u": url, "t": title}, ...]}
    """
    data = json.load(open(RESULTS, encoding="utf-8"))
    query = data["query"]
    results = data.get("results", [])
    state = json.load(open(STATE, encoding="utf-8"))
    added = 0
    for r in results:
        url = r.get("u", "")
        title = r.get("t", "")
        if not url.startswith("http"):
            continue
        dom = pf.root_domain(url)
        if not dom or dom in pf.BLOCKED:
            continue
        if dom in state["candidates"]:
            continue
        state["candidates"][dom] = {
            "domain": dom, "url": url, "title": title,
            "query": query, "verified": None,
        }
        added += 1
    if query not in state["done_queries"]:
        state["done_queries"].append(query)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    import os
    os.replace(tmp, STATE)
    print(f"query '{query}' marked done; +{added} new domains "
          f"(total {len(state['candidates'])})")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "next"
    {"plan": cmd_plan, "next": cmd_next, "add": cmd_add}.get(cmd, cmd_next)()
