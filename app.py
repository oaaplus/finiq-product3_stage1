
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="FinIQ Product 3", page_icon="⏱️", layout="wide")
BASE = Path(__file__).parent
DATA = BASE / "data"

@st.cache_data
def load():
    tx = pd.read_csv(DATA/"transactions_1000.csv", parse_dates=[
        "instruction_timestamp","bank_receipt_timestamp","timeout_deadline",
        "beneficiary_credit_timestamp","finiq_alert_timestamp"
    ])
    ev = pd.read_csv(DATA/"event_stream_1000.csv", parse_dates=["event_timestamp"])
    return tx, ev

tx, ev = load()
ghost = tx[tx["ground_truth_scenario"]=="LATE_CREDIT_GHOST_RISK"]
alerts = tx["finiq_alert_timestamp"].notna().sum()

st.title("FinIQ Product 3")
st.subheader("IMTO Transaction Timeline & Early-Exception Intelligence — Validation Prototype")
st.caption("Synthetic Nigeria-localized reference environment. FinIQ provides timeline intelligence only; the bank retains all transaction controls.")

c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Transactions", f"{len(tx):,}")
c2.metric("Timeline Alerts", f"{alerts:,}")
c3.metric("Ghost-Risk Cases", f"{len(ghost):,}")
c4.metric("Actual Timeouts", f"{int(tx.originator_timed_out_boolean.sum()):,}")
c5.metric("Uncertain Finality", f"{(tx.ground_truth_scenario=='UNCERTAIN_FINALITY').sum():,}")

st.markdown("### What this prototype is testing")
st.write(
    "Can FinIQ reconstruct an IMTO transaction timeline from approved event evidence, "
    "identify deterioration before the originating timeout boundary, and give the bank "
    "actionable warning time before a late-credit / ghost-risk condition develops?"
)

st.markdown("### Scenario population")
summary = pd.read_csv(DATA/"scenario_summary.csv")
st.dataframe(summary, use_container_width=True, hide_index=True)

st.markdown("### Ghost-risk focus")
st.write(
    "A ghost-risk case is modeled where the originator reaches timeout or outcome uncertainty, "
    "while the payment path later shows beneficiary credit/value movement. Timeout is not treated as proof of failure."
)
if len(ghost):
    med = ghost["warning_lead_seconds"].median()
    st.metric("Synthetic median alert-to-timeout lead", f"{med:.1f} sec")
    st.caption("This is a synthetic validation parameter, not a production performance claim.")
    st.dataframe(
        ghost[["finiq_transaction_id","channel_or_imto_code","instruction_timestamp",
               "finiq_alert_timestamp","timeout_deadline","beneficiary_credit_timestamp",
               "warning_lead_seconds"]].sort_values("instruction_timestamp"),
        use_container_width=True, hide_index=True
    )

st.info("Use the pages in the left navigation to inspect Early Exceptions, Ghost Risk, and individual Transaction Timelines.")
