
import streamlit as st
import pandas as pd
from pathlib import Path
st.set_page_config(page_title="Early Exceptions | FinIQ", layout="wide")
BASE=Path(__file__).resolve().parents[1]
tx=pd.read_csv(BASE/"data"/"transactions_1000.csv", parse_dates=["instruction_timestamp","finiq_alert_timestamp","timeout_deadline","beneficiary_credit_timestamp"])
st.title("Early Exceptions")
st.caption("Timeline alerts generated before the configured originating timeout boundary.")
a=tx[tx.finiq_alert_timestamp.notna()].copy()
a["seconds_to_timeout_at_alert"]=(a.timeout_deadline-a.finiq_alert_timestamp).dt.total_seconds()
st.metric("Transactions with timeline alerts", len(a))
st.dataframe(a[["finiq_transaction_id","channel_or_imto_code","ground_truth_scenario","finiq_alert_timestamp","timeout_deadline","seconds_to_timeout_at_alert","ground_truth_final_state"]].sort_values("seconds_to_timeout_at_alert"), use_container_width=True, hide_index=True)
st.warning("Scenario labels are synthetic ground truth for validation. A production FinIQ decision engine must not use them.")
