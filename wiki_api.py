import json, os
import wikipediaapi

wiki = wikipediaapi.Wikipedia(user_agent='wikigame (aslee@csuf.fullerton.edu)', language='en')

# set up cache and connection
BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(BASE, "cache", "links.json")
os.makedirs(os.path.join(BASE, "cache"), exist_ok = True)
cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}

# save cache
import time

def save_cache():
    tmp = CACHE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f)
    for _ in range(10):
        try:
            os.replace(tmp, CACHE_FILE)
            return
        except PermissionError:      # file briefly locked by another program
            time.sleep(0.2)
    print("warning: cache save skipped (file locked); will retry next save")

# get links FROM the page, check cache first:
def print_links(title):
    if title in cache:
        return cache[title]
    page = wiki.page(title)
    links = list(wiki.links(page, plnamespace=0).keys()) #exclude wiki specific pages
    cache[title] = links
    save_cache()
    return links

def print_back_links(title):
    key = f"__backlinks__:{title}"
    if key in cache:
        return cache[key]
    page = wiki.page(title)
    links = list(wiki.backlinks(page, blnamespace = 0, blfilterredir = "nonredirects").keys())
    cache[key] = links
    save_cache()
    return links

def disambiguous(title):
    page = wiki.page(title)
    if not page.exists():
        raise ValueError(f"{title} not found; check the exact title and capitalization")
    return any("disambiguation pages" in c for c in page.categories)

def print_redirects(title):
    key = f"__redirects__:{title}"
    if key in cache:
        return cache[key]
    links = list(wiki.backlinks(wiki.page(title), blfilterredir="redirects", blnamespace = 0).keys())
    cache[key] = links
    save_cache()
    return links

def print_summary(title):
    key = f"__summaries__:{title}"
    if key in cache:
        return cache[key]
    summary = wiki.page(title).summary
    cache[key] = summary
    save_cache()
    return summary