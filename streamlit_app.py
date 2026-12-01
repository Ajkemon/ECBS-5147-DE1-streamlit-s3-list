import os

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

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
    response = s3.list_buckets()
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
