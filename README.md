# Applied Data Lab

**[Open live dashboard](https://harshithkdas19.github.io/applied-data-lab/)**  ·  [Demand](https://harshithkdas19.github.io/applied-data-lab/demand.html)  ·  [Forecast](https://harshithkdas19.github.io/applied-data-lab/forecast.html)  ·  [Retrieval](https://harshithkdas19.github.io/applied-data-lab/retrieval.html)

Three interactive Python projects. Run any app locally without a cloud account or API key.

| Project | Question | Method |
| --- | --- | --- |
| [Demand dashboard](demand) | When should crews check bike availability? | SQLite window functions and rider segmentation |
| [Rental forecast](forecast) | Does a model outperform repeating last week? | Rolling backtest of gradient boosting |
| [Retrieval lab](retrieval) | Do spelling errors hurt search? | Word and character TF-IDF, Hit@k and MRR |

The browser demos use aggregated rental counts, saved predictions and precomputed retrieval scores. Run **python build_demo.py** to refresh the data. The full Python apps also support exports and custom retrieval cases.

## Run locally

For the browser demos, run **python -m http.server 8080 --bind 127.0.0.1 --directory docs** from the repository root and open http://127.0.0.1:8080/. Windows users can double-click **start-local.bat**. Press Ctrl+C to stop the server.

### Full Streamlit apps

From the repository root with Python 3.12 in a virtual environment, run the install command and choose one app.

~~~sh
python -m pip install -r requirements.txt
python -m streamlit run demand/app.py
python -m streamlit run forecast/app.py
python -m streamlit run retrieval/app.py
~~~

Run all checks with **python -m unittest -v**. These cover totals, duplicate rejection, ranking, a future target perturbation and all three Streamlit interfaces.

## Findings and limits

**Operations.** The 17,379 recorded hours account for 3,292,679 rentals. Working days peak at 17:00 (525 rides per observed hour), compared with 13:00 on days off (373). Registered riders average 468 at the working-day peak. Check availability before the evening rush and move weekend checks earlier. System totals cannot identify which stations need bikes. Of 17,544 calendar hours, 165 are absent. The dashboard excludes them from averages instead of assuming zero demand.

**Forecasting.** On 2,129 comparable hours in October–December 2012, mean absolute error fell from 70.60 to 53.68 rides per hour (24.0%). The model refits at each month boundary and uses calendar fields and exact timestamp lags of 24, 48, 168 and 336 hours. The 24-hour forecast assumes the latest lag is available. Hours without a weekly comparison are omitted. Neither rider subtotals nor future weather enter the model. Inspect large misses before using this historical result for planning.

**Search.** Try the 12 synthetic support queries, then correct “invoces” to “invoices” and compare the ranks. Each question has one relevant passage. The hybrid score blends word and character cosine similarity. Spelling overlap can recover typos but cannot reliably resolve synonyms such as reimbursed and refund. Use separate labeled data before selecting weights for deployment. This evaluates retrieval only.

## Data attribution

Unmodified hour.csv from Hadi Fanaee-T, [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Capital Bikeshare, 2011–2012. See also Fanaee-T and Gama, [Event labeling combining ensemble detectors and background knowledge](https://doi.org/10.1007/s13748-013-0040-3).
