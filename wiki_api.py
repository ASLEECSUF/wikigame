import wikipediaapi

wiki = wikipediaapi.Wikipedia(user_agent='wikigame (aslee@csuf.fullerton.edu)', language='en')

page_py = wiki.page('Python_(programming_language)')

# checking if exists: print("Page - Exists: %s" % page_py.exists())
# print("Page - Exists: %s" % page_missing.exists())

# get links FROM the page:
def print_links(page):
    links = wiki.links(page, plnamespace=0) #exclude wiki specific pages
    for title in sorted(links.keys()):
        print("%s: %s" % (title, links[title]))

def print_back_links(page):
    links = wiki.backlinks(page, plnamespace=0)
    for title in sorted(links.keys()):
        print("%s: %s" % (title, links[title]))

test_page = wiki.page("United States")
print_links(test_page)
print_back_links(test_page)