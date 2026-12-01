import os

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

st.title("My S3 buckets")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
s3 = boto3.client("s3")

try:
    response = s3.list_buckets()
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

for bucket in response["Buckets"]:
    st.write(bucket["Name"])
