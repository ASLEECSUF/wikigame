import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "aima-python"))
from aima.search import Problem, astar_search
from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer("all-MiniLM-L6-v2")

from wiki_api import print_links, disambiguous, print_redirects, print_back_links, print_summary, save_cache

LIMIT = 200 #budget/number of actions
START = ""
TARGET = ""
HEURISTICWEIGHT = 20

#backlink context
MAX_BACKLINKS = 500 #ignore for larger articles w/ enough context
BACKLINK_DISCOUNT = 0.9 

class WikiGame(Problem):
    def __init__(self, start, target, budget=LIMIT):
        super().__init__(start, target)
        self.fetches = 0
        self.budget = budget
        self.target_vec = model.encode(f"{target}. {print_summary(target)}", convert_to_tensor = True)
        self.goal_aliases = { target } | set(print_redirects(target))
        self.backlinks = set(print_back_links(target))
        self.scores = {}

        backlinks = sorted(self.backlinks)
        if 0 < len(backlinks) <= MAX_BACKLINKS:
            self.backlink_vecs = model.encode(backlinks, convert_to_tensor = True)
        else:
            self.backlink_vecs = None

    def actions(self, state):
        self.fetches += 1
        print(f"Step {self.fetches}: {state}")
        if self.fetches > self.budget:
            raise RuntimeError(f"fetch budget of {self.budget} exceeded")
        
        links = print_links(state)

        new = [l for l in links if l not in self.scores]
        if new:
           candidates = model.encode(new, convert_to_tensor = True)
           sims = util.cos_sim(candidates, self.target_vec).squeeze(1)

           if self.backlink_vecs is not None:
               similarity_backlink = util.cos_sim(candidates, self.backlink_vecs).max(dim = 1).values
               sims = sims.maximum(BACKLINK_DISCOUNT * similarity_backlink)

           self.scores.update(zip(new, (1 - sims).tolist()))
           for l in new:
               if l in self.backlinks:
                   self.scores[l] *= 0.1
               if l in self.goal_aliases:
                   self.scores[l] = 0.0
        return links

    def result(self, state, action):
        return action

    def goal_test(self, state):
        return state in self.goal_aliases or state in self.backlinks

    def h(self, node):
        return self.scores.get(node.state, 1.0)

if __name__ == "__main__":
    if(disambiguous(TARGET)):
        print("Target is disambiguous; use a specific article title instead")
        sys.exit(1)
    prob = WikiGame(START, TARGET)
    node = astar_search(prob, h=lambda n: HEURISTICWEIGHT * prob.h(n), display = True)

    path = node.path_states() if node else []
    if node and path[-1] not in prob.goal_aliases:
        path.append(TARGET)
    print(path if node else "no path", "| fetches:", prob.fetches)
    if node:
        print(f"Solution # of steps: {len(path) - 1}")

    save_cache()