import os

import boto3
import streamlit as st

st.title("My S3 buckets")

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
s3 = boto3.client("s3")

response = s3.list_buckets()
for bucket in response["Buckets"]:
    st.write(bucket["Name"])
