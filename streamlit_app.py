import os
import time
from datetime import datetime, timezone

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

# Price per request in USD, used for the cost estimate of each call (S3 in eu-west-1: $0.005 per 1,000 LIST requests)
PRICES = {"list_buckets": 0.005 / 1000}


def call_aws(client, operation, **kwargs):
    """Call AWS and log the call for the "Under the hood" panel."""
    start = time.perf_counter()
    response = getattr(client, operation)(**kwargs)
    st.session_state.setdefault("calls", []).append({
        "timestamp": datetime.now(timezone.utc),
        "service": client.meta.service_model.service_name,
        "operation": operation,
        "request_id": response["ResponseMetadata"]["RequestId"],
        "latency_ms": round((time.perf_counter() - start) * 1000),
        "est_cost_usd": PRICES[operation],
    })
    return response


def under_the_hood():
    """Show every AWS call made in this session."""
    calls = st.session_state.get("calls", [])
    with st.expander(f"Under the hood: {len(calls)} AWS calls"):
        st.dataframe(
            calls,
            hide_index=True,
            column_config={
                "timestamp": st.column_config.DatetimeColumn(format="HH:mm:ss"),
                "est_cost_usd": st.column_config.NumberColumn(format="$%.6f"),
            },
        )
        st.caption(f"Estimated total: ${sum(call['est_cost_usd'] for call in calls):.6f}")


st.set_page_config(page_title="My S3 buckets", page_icon="🪣")
st.title("🪣 My S3 buckets")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables.
# The login box collapses once the credentials are correct.
logged_in = (
    st.session_state.get("username") == os.environ["APP_USERNAME"]
    and st.session_state.get("password") == os.environ["APP_PASSWORD"]
)
with st.expander("Logged in" if logged_in else "Log in", expanded=not logged_in):
    st.text_input("Username", key="username")
    st.text_input("Password", type="password", key="password")
if not logged_in:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
try:
    s3 = boto3.client("s3")
    response = call_aws(s3, "list_buckets")
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

buckets = response["Buckets"]
st.metric("Buckets", len(buckets))
st.dataframe(
    [{"Name": bucket["Name"], "Created": bucket["CreationDate"]} for bucket in buckets],
    hide_index=True,
    column_config={"Created": st.column_config.DatetimeColumn(format="YYYY-MM-DD")},
)

under_the_hood()
