
import streamlit as st
import pandas as pd
from pathlib import Path
st.set_page_config(page_title="Ghost Risk | FinIQ", layout="wide")
BASE=Path(__file__).resolve().parents[1]
tx=pd.read_csv(BASE/"data"/"transactions_1000.csv", parse_dates=["instruction_timestamp","finiq_alert_timestamp","timeout_deadline","beneficiary_credit_timestamp"])
ev=pd.read_csv(BASE/"data"/"event_stream_1000.csv", parse_dates=["event_timestamp"])
g=tx[tx.ground_truth_scenario=="LATE_CREDIT_GHOST_RISK"].copy()
st.title("Ghost-Risk Cases")
st.caption("Originator timeout/outcome uncertainty followed by later beneficiary-credit evidence.")
st.metric("Synthetic ghost-risk cases",len(g))
ids=g.finiq_transaction_id.tolist()
tid=st.selectbox("Select transaction",ids)
r=g[g.finiq_transaction_id==tid].iloc[0]
c1,c2,c3,c4=st.columns(4)
c1.metric("Channel",r.channel_or_imto_code)
c2.metric("Timeout window",f"{r.configured_timeout_seconds}s")
c3.metric("Warning lead",f"{r.warning_lead_seconds:.1f}s")
late=(r.beneficiary_credit_timestamp-r.timeout_deadline).total_seconds()
c4.metric("Credit after timeout",f"{late:.2f}s")
st.markdown("### Timeline")
e=ev[ev.finiq_transaction_id==tid].sort_values("event_timestamp").copy()
e["from_instruction_sec"]=(e.event_timestamp-r.instruction_timestamp).dt.total_seconds().round(3)
e["classification"]=e.event_source.map(lambda x:"FINIQ INFERENCE" if x=="FINIQ_INFERENCE" else "OBSERVED / SIMULATED EVIDENCE")
st.dataframe(e[["from_instruction_sec","event_timestamp","event_type","event_source","classification"]],use_container_width=True,hide_index=True)
st.markdown("### State divergence")
st.error("Originator: TIMEOUT / OUTCOME UNCERTAIN")
st.success("Payment path: LATER BENEFICIARY CREDIT EVIDENCED")
st.caption("This screen demonstrates the modeled divergence. It does not claim a real bank-specific timeout or finality rule.")
