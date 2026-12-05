import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pandas as pd
from wiki_problem import WikiGame
from aima.search import astar_search, best_first_graph_search
from wiki_api import save_cache

BUDGET = 500
RUN = {"greedy": lambda p: best_first_graph_search(p, f=p.h),
       "wA* w=20": lambda p: astar_search(p, h=lambda n: 20 * p.h(n))}

df = pd.read_csv(os.path.join(HERE, "results.csv"))
for _, r in df[~df["success"]].iterrows():
    p = WikiGame(r["start"], r["target"], budget=BUDGET)
    try:
        node = RUN[r["variant"]](p)
    except RuntimeError:
        node = None
    path = node.path_states() if node else []
    if node and path[-1] not in p.goal_aliases:
        path.append(r["target"])
    print(f"{r['variant']:9} {r['start']} -> {r['target']}: "
          f"{'OK, ' + str(len(path) - 1) + ' clicks' if node else 'FAIL'}, {p.fetches} fetches")
    save_cache()