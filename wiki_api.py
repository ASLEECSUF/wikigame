import json, os
import wikipediaapi

wiki = wikipediaapi.Wikipedia(user_agent='wikigame (aslee@csuf.fullerton.edu)', language='en')

# set up cache and connection
CACHE_FILE = "cache/links.json"
os.makedirs("cache", exist_ok=True)
cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}

# save cache
def save_cache():
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f)

# checking if exists: print("Page - Exists: %s" % page_py.exists())
# print("Page - Exists: %s" % page_missing.exists())
def page_exists(page):
    return page.exists()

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
    categories = wiki.page(title).categories
    return any("disambiguation pages" in c for c in categories)

def print_redirects(title):
    key = f"__redirects__:{title}"
    if key in cache:
        return cache[key]
    links = wiki.backlinks(wiki.page(title), blfilterredir="redirects", blnamespace = 0)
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