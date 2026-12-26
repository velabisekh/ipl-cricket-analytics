import os
from pathlib import Path

import snowflake.connector
import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def get_snowflake_connection():
    """Create a Snowflake connection using local env or Streamlit secrets."""

    try:
        config = dict(st.secrets["snowflake"])
    except (StreamlitSecretNotFoundError, KeyError):
        config = {
            key: os.getenv(key)
            for key in [
                "SNOWFLAKE_ACCOUNT",
                "SNOWFLAKE_USER",
                "SNOWFLAKE_PASSWORD",
                "SNOWFLAKE_WAREHOUSE",
                "SNOWFLAKE_DATABASE",
                "SNOWFLAKE_ROLE",
            ]
        }
        config["SNOWFLAKE_ROLE"] = os.getenv(
            "DASHBOARD_SNOWFLAKE_ROLE",
            "IPL_DASHBOARD_READONLY",
        )

    required = [
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_ROLE",
    ]

    missing = [key for key in required if not config.get(key)]

    if missing:
        raise ValueError(
            f"Missing Snowflake configuration: {', '.join(missing)}"
        )

    return snowflake.connector.connect(
        account=config["SNOWFLAKE_ACCOUNT"],
        user=config["SNOWFLAKE_USER"],
        password=config["SNOWFLAKE_PASSWORD"],
        warehouse=config["SNOWFLAKE_WAREHOUSE"],
        database=config["SNOWFLAKE_DATABASE"],
        schema="ANALYTICS",
        role=config["SNOWFLAKE_ROLE"],
        login_timeout=20,
    )
