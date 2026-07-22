
import streamlit as st
import pandas as pd
from pathlib import Path
st.set_page_config(page_title="Transaction Timeline | FinIQ", layout="wide")
BASE=Path(__file__).resolve().parents[1]
tx=pd.read_csv(BASE/"data"/"transactions_1000.csv", parse_dates=["instruction_timestamp","finiq_alert_timestamp","timeout_deadline","beneficiary_credit_timestamp"])
ev=pd.read_csv(BASE/"data"/"event_stream_1000.csv", parse_dates=["event_timestamp"])
st.title("Transaction Timeline")
scenario=st.selectbox("Filter scenario",["ALL"]+sorted(tx.ground_truth_scenario.unique().tolist()))
f=tx if scenario=="ALL" else tx[tx.ground_truth_scenario==scenario]
tid=st.selectbox("Transaction",f.finiq_transaction_id.tolist())
r=tx[tx.finiq_transaction_id==tid].iloc[0]
e=ev[ev.finiq_transaction_id==tid].sort_values("event_timestamp").copy()
e["seconds_from_instruction"]=(e.event_timestamp-r.instruction_timestamp).dt.total_seconds().round(3)
st.write(f"**Scenario (development ground truth):** {r.ground_truth_scenario}")
st.write(f"**Channel:** {r.channel_or_imto_code}  |  **Configured timeout:** {r.configured_timeout_seconds}s")
st.dataframe(e[["sequence_number","seconds_from_instruction","event_timestamp","event_type","event_source"]],use_container_width=True,hide_index=True)
st.caption("FINIQ_INFERENCE events are model-derived. Other events are synthetic observations representing plausible transaction-path evidence.")
