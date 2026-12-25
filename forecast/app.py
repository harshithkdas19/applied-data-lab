from pathlib import Path
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
import streamlit as st

def backtest(data):
    times = pd.to_datetime(data.dteday) + pd.to_timedelta(data.hr, unit="h")
    y = pd.Series(data.cnt.to_numpy(), index=times).sort_index()
    x = data.set_index(times)[["hr", "weekday", "workingday", "holiday", "mnth"]].sort_index()
    for hours in (24, 48, 168, 336):
        x[f"lag_{hours}"] = y.shift(freq=pd.Timedelta(hours=hours))
    reports = []
    for month in range(10, 13):
        start = pd.Timestamp(2012, month, 1)
        train = x.index < start
        test = (x.index >= start) & (x.index < start + pd.offsets.MonthBegin()) & x.lag_168.notna()
        model = HistGradientBoostingRegressor(random_state=7, early_stopping=False)
        model.fit(x[train], y[train])
        reports.append(pd.DataFrame({"actual": y[test], "last_week": x.lag_168[test],
                                     "forecast": model.predict(x[test]).clip(0)}))
    return pd.concat(reports)

def scores(rows):
    return {key: mean_absolute_error(rows.actual, rows[key]) for key in ["last_week", "forecast"]}

def main():
    st.set_page_config(page_title="Demand forecast", layout="wide")
    st.caption("CAPITAL BIKESHARE   /   Q4 2012   /   ROLLING 24-HOUR HORIZON")
    st.title("Can we beat last week's hourly count?")
    data = pd.read_csv(Path(__file__).resolve().parents[1] / "hour.csv")
    frame = st.cache_data(backtest)(data)
    month = st.radio("Evaluation window", ["Quarter", "October", "November", "December"], horizontal=True)
    if month != "Quarter":
        frame = frame[frame.index.month_name() == month]
    errors = scores(frame)
    a, b, c = st.columns(3)
    a.metric("Last week · MAE", round(errors["last_week"], 2))
    b.metric("Model · MAE", round(errors["forecast"], 2))
    c.metric("Error reduction", f'{1-errors["forecast"]/errors["last_week"]:.1%}')
    st.caption("Errors are in rides per hour. Monthly refits use past records only. Each prediction uses observations through 24 hours before its timestamp.")
    st.line_chart(frame.resample("D").mean())
    st.subheader("Largest hourly misses")
    st.dataframe(frame.assign(error=(frame.actual-frame.forecast).abs()).nlargest(12, "error"))
    st.download_button("Export predictions", frame.to_csv(), "predictions.csv")

if __name__ == "__main__":
    main()
