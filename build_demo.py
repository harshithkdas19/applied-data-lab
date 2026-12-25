"""Regenerate the static demo data from the repository root."""
import json
from pathlib import Path
import pandas as pd
from forecast.app import backtest
from retrieval.app import evaluate

data = pd.read_csv("hour.csv")
hours = data.groupby(["yr","mnth","workingday","hr"]).agg(
    n=("cnt","size"), total=("cnt","sum"), members=("registered","sum")).reset_index()
pred = backtest(data).round(3)
pred.index = pred.index.strftime("%m-%d %H")
cases = pd.read_csv("retrieval/cases.csv")
results = []
for step in range(21):
    result = evaluate(cases, step/20)
    results.append([[int(r) if pd.notna(r) else 0, doc]
                    for r,doc in zip(result["rank"],result.retrieved)])
payload = dict(hours=hours.values.tolist(),pred=pred.reset_index().values.tolist(),
               cases=cases.values.tolist(),results=results)
Path("docs/data.js").write_text("const lab="+json.dumps(payload,allow_nan=False)+";", encoding="utf8")
