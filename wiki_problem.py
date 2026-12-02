import sys
sys.path.insert(0, "aima-python")
from aima.search import Problem, astar_search

from wiki_api import print_links

LIMIT = 200 #budget/number of actions

class WikiGame(Problem):
    def __init__(self, start, target, budget=LIMIT):
        super().__init__(start, target)
        self.fetches = 0
        self.budget = budget

    def actions(self, state):
        self.fetches += 1
        if self.fetches > self.budget:
            raise RuntimeError(f"fetch budget of {self.budget} exceeded")
        return print_links(state)

    def result(self, state, action):
        return action

    def heuristic(self, node):
        return 0 #placeholder

if __name__ == "__main__":
    prob = WikiGame("United States", "Alaska")
    node = astar_search(prob, display = True)
    print(node.path_states() if node else "no path | fetches: ", prob.fetches)