from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent

def analyze(frame, months=(1, 12), years=(0, 1)):
    if frame.duplicated(["dteday", "hr"]).any() or frame.isna().any().any():
        raise ValueError("Duplicate hours or missing values")
    if not frame.cnt.eq(frame.casual + frame.registered).all():
        raise ValueError("Rider counts do not reconcile")
    with sqlite3.connect(":memory:") as db:
        frame.to_sql("trips", db, index=False)
        return pd.read_sql((ROOT / "peak.sql").read_text(), db, params=(*months, *years))

def main():
    st.set_page_config(page_title="Capital | Demand", layout="wide")
    st.caption("CAPITAL BIKESHARE  /  WASHINGTON, DC  /  2011–12")
    st.title("When should crews rebalance bikes?")
    year = st.sidebar.radio("Period", ["Both years", "2011", "2012"])
    months = st.sidebar.slider("Months in each year", 1, 12, (1, 12))
    years = {"Both years": (0, 1), "2011": (0, 0), "2012": (1, 1)}[year]
    result = analyze(pd.read_csv(ROOT.parent / "hour.csv"), months, years)
    tiles = st.columns(3)
    tiles[0].metric("Recorded rides", f"{result.rides.sum():,}")
    for flag, label in enumerate(["Days off", "Working days"]):
        peak = result.query("workingday == @flag and peak_rank == 1").iloc[0]
        tiles[flag+1].metric(label + " · peak", f"{int(peak.hr):02}:00", f"{peak.mean_rides:.1f} rides/hour", delta_color="off")
    st.subheader("Average rides per observed hour")
    chart = result.pivot(index="hr", columns="workingday", values="mean_rides")
    chart.columns = ["Days off", "Working days"]
    st.line_chart(chart, color=["#d97930", "#008780"], x_label="Hour of day")
    st.caption("Days off include weekends and holidays. Missing hours are excluded. Check station inventory before routing crews.")
    flag = int(st.radio("Rider mix", ["Days off", "Working days"], horizontal=True) == "Working days")
    st.bar_chart(result.query("workingday == @flag").set_index("hr")[["casual_mean", "member_mean"]])
    st.dataframe(result.round(2), hide_index=True)
    st.download_button("Download hourly breakdown", result.to_csv(index=False), "peaks.csv")

if __name__ == "__main__":
    main()
