import json, os, time
import requests
import wikipediaapi

wiki = wikipediaapi.Wikipedia(user_agent='wikigame (aslee@csuf.fullerton.edu)', language='en')

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "wikigame (aslee@csuf.fullerton.edu)"}

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(BASE, "cache", "links.json")
os.makedirs(os.path.join(BASE, "cache"), exist_ok = True)
cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}

def save_cache():
    tmp = CACHE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f)
    for _ in range(10):
        try:
            os.replace(tmp, CACHE_FILE)
            return
        except PermissionError:
            time.sleep(0.2)
    print("warning: cache save skipped (file locked); will retry next save")

def print_links(title):
    if title in cache:
        return cache[title]
    page = wiki.page(title)
    links = list(wiki.links(page, plnamespace=0).keys())
    cache[title] = links
    return links

def print_back_links(title):
    key = f"__backlinks__:{title}"
    if key in cache:
        return cache[key]
    page = wiki.page(title)
    links = list(wiki.backlinks(page, blnamespace = 0, blfilterredir = "nonredirects").keys())
    cache[key] = links
    return links

def disambiguous(title):
    page = wiki.page(title)
    if not page.exists():
        raise ValueError(f"{title} not found; check the exact title and capitalization")
    return any("disambiguation pages" in c for c in page.categories)

def print_redirects(title):
    key = f"__redirects_to__:{title}"
    if key in cache:
        return cache[key]
    params = {"action": "query", "format": "json", "titles": title,
              "prop": "redirects", "rdnamespace": 0, "rdlimit": "max"}
    redirects = []
    while True:
        data = requests.get(API, params=params, headers=HEADERS, timeout=30).json()
        for page in data["query"]["pages"].values():
            redirects += [r["title"] for r in page.get("redirects", [])]
        if "continue" not in data:
            break
        params.update(data["continue"])
    cache[key] = redirects
    return redirects

def print_summary(title):
    key = f"__summaries__:{title}"
    if key in cache:
        return cache[key]
    summary = wiki.page(title).summary
    cache[key] = summary
    return summary