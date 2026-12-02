import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import json
from wiki_api import wiki, disambiguous


def random_titles(n):
    titles = []
    while len(titles) < n:
        for t in wiki.random(limit = 50, min_size = 5000).keys(): # min size to avoid tiny articles
            if t not in titles and not disambiguous(t):
                titles.append(t)
    return titles[:n]

N = 10
titles = random_titles(2 * N)
pairs = [(titles[i], titles[i + N]) for i in range(N)]
with open(os.path.join(HERE, "pairs.json"), "w", encoding="utf-8") as f:
     json.dump(pairs, f, indent = 1)
print(pairs)