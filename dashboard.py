import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Semantic cache and routing", layout="wide")
df = pd.read_sql("SELECT * FROM request_log ORDER BY ts", sqlite3.connect("requests.db"))
if df.empty:
    st.warning("No requests logged yet.")
    st.stop()
df["time"] = pd.to_datetime(df["ts"], unit="s")

st.title("Semantic cache and cost-aware routing")
st.caption("Costs are simulated from a price table (local models are free). "
           "Includes every logged request: tests, eval runs and replays.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Requests", len(df))
c2.metric("Cache hit rate", f"{df['cache_hit'].mean():.0%}")
c3.metric("Avg cost / request", f"${df['cost'].mean():.6f}")
c4.metric("Total simulated cost", f"${df['cost'].sum():.4f}")

left, right = st.columns(2)
left.subheader("Route split")
left.bar_chart(df["route"].value_counts())
right.subheader("Average cost by route")
right.bar_chart(df.groupby("route")["cost"].mean())

st.subheader("Cumulative simulated cost over time")
st.line_chart(df.set_index("time")["cost"].cumsum())

st.subheader("Latency by route (ms)")
st.caption("Model-route latencies were measured on a CPU-only laptop under load and are indicative only. "
           "Cache hits are reliable.")
lat = df.groupby("route")["latency_ms"].agg(
    requests="count", p50="median", p95=lambda s: s.quantile(0.95))
st.dataframe(lat)

st.subheader("Recent requests")
st.dataframe(df[["time", "query", "route", "model", "cost", "latency_ms", "cache_score"]]
             .tail(25).iloc[::-1])
