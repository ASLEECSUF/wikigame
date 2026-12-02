import pandas as pd
import os
HERE = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(os.path.join(HERE, "results.csv"))
print(df.groupby("variant").agg(
    success_rate=("success", "mean"),
    avg_clicks=("clicks", "mean"),       # successful games only
    avg_fetches=("fetches", "mean"),
    avg_seconds=("seconds", "mean"),
).round(2))

# fair comparison: only pairs that every variant solved
solved_by_all = df.groupby(["start", "target"])["success"].transform("all")
print(df[solved_by_all].groupby("variant")[["clicks", "fetches"]].mean().round(2))