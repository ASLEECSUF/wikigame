import threading
import tkinter as tk
from tkinter import ttk
from wiki_problem import WikiGame, HEURISTICWEIGHT
from aima.search import astar_search, best_first_graph_search
from wiki_api import disambiguous, save_cache
# Create the main application window
root = tk.Tk()
root.title("Wiki Game Search Agent")
# Set the window size
root.geometry("640x460")
# Run the search in the background so the window doesn't freeze
def search(start, target, variant):
    try:
        if disambiguous(target):
            raise ValueError("Target is a disambiguation page; use a specific article")
        p = WikiGame(start, target)
        if variant == "Greedy":
            node = best_first_graph_search(p, f=p.h)
        else:
            node = astar_search(p, h=lambda n: HEURISTICWEIGHT * p.h(n))
        path = node.path_states()
        if path[-1] not in p.goal_aliases:
            path.append(target)
        result = (" ->\n".join(path) +
                  f"\n\nClicks: {len(path) - 1}   Fetches: {p.fetches}")
    except RuntimeError:
        result = "No path found within the fetch budget."
    except Exception as e:
        result = f"Error: {e}"
    save_cache()
    root.after(0, lambda: show_result(result))
# Display the result and re-enable the button
def show_result(result):
    textbox.delete("1.0", tk.END)
    textbox.insert(tk.END, result)
    search_button.config(state="normal")
# Function to handle the button press
def on_search():
    search_button.config(state="disabled")
    textbox.delete("1.0", tk.END)
    textbox.insert(tk.END, "Searching...")
    threading.Thread(target=search, args=(start_var.get().strip(), target_var.get().strip(),
                                          variant_var.get()), daemon=True).start()
# Variables to store inputs
start_var = tk.StringVar()
target_var = tk.StringVar()
variant_var = tk.StringVar(value=f"Weighted A* (w={HEURISTICWEIGHT})")
# Create labels and inputs
ttk.Label(root, text="Start article").grid(row=0, column=0, padx=10, pady=10, sticky="w")
start_entry = ttk.Entry(root, textvariable=start_var, width=50)
start_entry.grid(row=0, column=1, padx=10, pady=10)
ttk.Label(root, text="Target article").grid(row=1, column=0, padx=10, pady=10, sticky="w")
target_entry = ttk.Entry(root, textvariable=target_var, width=50)
target_entry.grid(row=1, column=1, padx=10, pady=10)
ttk.Label(root, text="Search").grid(row=2, column=0, padx=10, pady=10, sticky="w")
variant_dropdown = ttk.Combobox(root, textvariable=variant_var, values=[f"Weighted A* (w={HEURISTICWEIGHT})",
                                "Greedy"], state="readonly", width=47)
variant_dropdown.grid(row=2, column=1, padx=10, pady=10)
# Button to start the search
search_button = ttk.Button(root, text="Find path", command=on_search)
search_button.grid(row=3, column=0, padx=10, pady=10, sticky="nw")
# Create a textbox for the path and stats
textbox = tk.Text(root, height=16, width=50)
textbox.grid(row=3, column=1, padx=10, pady=10)
# Start the Tkinter event loop
root.mainloop()