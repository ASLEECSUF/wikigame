# Wiki Game Search Agent

A heuristic search agent for the Wiki Game: starting from one Wikipedia article, reach a target article by clicking only links inside articles, in as few clicks as possible. The agent uses the AIMA textbook's search code (greedy best-first search and weighted A*) with a heuristic built from sentence embeddings and the target's incoming links.

CPSC 481 final project, Andrew Lee.

## Layout

```
wikigame/
├── wiki_api.py          Access to Wikipedia: article links, backlinks, redirects, intro text, disambiguation check; local cache
├── wiki_problem.py      WikiGame, the search problem (a subclass of AIMA's Problem) and the heuristic
├── gui.py               Tkinter window to run one game and see the path, clicks and fetches
├── aima-python/         The textbook's code (not in this repo; see Setup)
├── cache/
│   └── links.json       Cache of Wikipedia API results (created automatically; not in this repo)
└── tests/
    ├── make_test_pairs.py   Draws random start/target article pairs and writes pairs.json
    ├── evaluation.py        Runs each search variant on every pair in pairs.json and writes results.csv
    ├── summarize.py         Prints success rate and averages per variant from results.csv
    ├── rerun_failures.py    Reruns the failed games in results.csv with a 500-fetch budget
    ├── pairs.json           The 30 test pairs
    ├── pairs_tuning.json    The 10 tuning pairs used to choose the weight and the backlink discount
    ├── results.csv          Final greedy run on the test pairs
    ├── results1.csv         First weight sweep (w = 5, 10, 20, 50 and greedy; 7 pairs)
    ├── results_discount.csv Backlink-discount tuning (0.8, 0.9, 1.0) on the tuning pairs
    └── results_buggy.csv    First main evaluation, from before the redirect fix
```

### What each code file does

- **wiki_api.py** calls the MediaWiki API through the Wikipedia-API library (and `requests` for the redirect lookup). Functions:
  - `print_links(title)`: article links on a page (articles only, no Category:/Template: pages).
  - `print_back_links(title)`: articles that link to a page.
  - `print_redirects(title)`: titles that redirect to a page.
  - `print_summary(title)`: a page's intro text.
  - `disambiguous(title)`: raises an error if the page doesn't exist; returns True for disambiguation pages.
  - `save_cache()`: writes all results to `cache/links.json` through a temporary file, so an interrupted save can't corrupt it.
- **wiki_problem.py** defines `WikiGame`:
  - state = article title, actions = its links, result = the clicked article;
  - `goal_test` accepts the target, any redirect to it, or any page that links to it (the final click is added afterward);
  - `h(n)` = 1 − cosine similarity between the link title and the target's title + intro, using the `all-MiniLM-L6-v2` embedding model. For targets with 500 or fewer backlinks, links are also compared with the backlink titles. Backlinks are scored × 0.1 and redirects get 0;
  - raises `RuntimeError` when the fetch budget (200 by default) is exceeded.
  Running the file directly solves one game with weighted A*.
- **gui.py** opens a window: enter a start and target article, choose weighted A* (w = 20) or greedy, and press Find path.

## Setup

Requires Python 3.12 (or newer) and an internet connection. No API keys are needed.

1. Install the libraries:
   ```
   pip install wikipedia-api sentence-transformers requests numpy pandas
   ```
   `sentence-transformers` installs PyTorch. Tkinter comes with Python.
2. Clone the textbook code into the project folder, at the commit used in class:
   ```
   git clone https://github.com/aimacode/aima-python.git
   cd aima-python
   git checkout 49ebbc3
   cd ..
   ```
3. Optional: in `wiki_api.py`, change the contact email in the `user_agent` / `HEADERS` strings to your own. Wikipedia asks API clients to identify themselves.

The first run downloads the embedding model (about 90 MB). The `cache/` folder is created automatically, and pages are fetched from Wikipedia the first time they are needed, so early runs are slower.

## Usage

Run all commands from the `wikigame` folder.

**GUI (one game):**
```
python gui.py
```
Use exact article titles, as they appear in the article's URL (for example `Chilean cruiser Esmeralda (1883)`, not `Chilean Cruiser...`).

**One game from the command line:** set `START` and `TARGET` near the top of `wiki_problem.py`, then
```
python wiki_problem.py
```

**Evaluation:**
```
python tests/make_test_pairs.py     # writes a NEW random tests/pairs.json (overwrites the existing one)
python tests/evaluation.py          # writes tests/results.csv (overwrites it)
python tests/summarize.py           # prints the summary of tests/results.csv
python tests/rerun_failures.py      # reruns failed games with a 500-fetch budget
```
Skip `make_test_pairs.py` to reuse the included 30 test pairs.

## Settings

| File | Setting | Default | Meaning |
|---|---|---|---|
| wiki_problem.py | `LIMIT` | 200 | Fetch budget per game |
| wiki_problem.py | `HEURISTICWEIGHT` | 20 | Weight w in f(n) = g(n) + w·h(n) |
| wiki_problem.py | `MAX_BACKLINKS` | 500 | Use backlink titles as extra comparison points only for targets with at most this many backlinks (0 turns this off) |
| wiki_problem.py | `BACKLINK_DISCOUNT` | 0.9 | Scale on similarity to a backlink title |
| tests/evaluation.py | `WEIGHTS` | [20] | Weights to run as weighted A* |
| tests/evaluation.py | `INCLUDE_GREEDY` | True | Also run greedy best-first search |

## Results files

Each `results*.csv` has one row per game: `start, target, variant, success, clicks, fetches, seconds, path`. `fetches` is the number of pages expanded (201 means the 200-fetch budget ran out). `seconds` depends mostly on how many pages were already cached, so the report does not use it.

## Links

- aima-python: https://github.com/aimacode/aima-python
- Wikipedia-API: https://pypi.org/project/Wikipedia-API/
- sentence-transformers: https://www.sbert.net/
- all-MiniLM-L6-v2: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
