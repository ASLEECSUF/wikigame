import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import csv, json, time
from wiki_problem import WikiGame           # import first: it sets up the aima path
from aima.search import astar_search, best_first_graph_search
from wiki_api import save_cache


WEIGHTS = [20]
INCLUDE_GREEDY = True

VARIANTS = {}
if INCLUDE_GREEDY:
    VARIANTS["greedy"] = lambda p: best_first_graph_search(p, f=p.h)
for w in WEIGHTS:
    VARIANTS[f"wA* w={w}"] = lambda p, w=w: astar_search(p, h=lambda n: w * p.h(n))

pairs = json.load(open(os.path.join(HERE, "pairs.json"), encoding="utf-8"))
with open(os.path.join(HERE, "results.csv"), "w", newline="", encoding="utf-8") as f:
    out = csv.writer(f)
    out.writerow(["start", "target", "variant", "success", "clicks", "fetches", "seconds", "path"])
    for start, target in pairs:
        for name, run in VARIANTS.items():
            p = WikiGame(start, target)
            t = time.time()
            try:
                node = run(p)
            except RuntimeError:            # fetch budget exceeded = failure
                node = None
            secs = time.time() - t
            path = node.path_states() if node else []
            if node and path[-1] not in p.goal_aliases:
                path.append(target)
            out.writerow([start, target, name, node is not None,
                          len(path) - 1 if node else "", p.fetches,
                          f"{secs:.1f}", " -> ".join(path)])
            f.flush()                       # results survive a crash
            print(f"{name:9} {start} -> {target}: {'OK' if node else 'FAIL'}, "
                  f"{len(path) - 1 if node else '-'} clicks, {p.fetches} fetches")
        save_cache()