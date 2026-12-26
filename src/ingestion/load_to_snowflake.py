import os
import sys
import argparse
from pathlib import Path

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

DATABASE = os.getenv("SNOWFLAKE_DATABASE")
SCHEMA = os.getenv("SNOWFLAKE_SCHEMA")


# CSV files and Snowflake table configurations
TABLE_CONFIG = {
    "RAW_MATCHES": {
        "file": BASE_DIR / "data/processed/matches.csv",
        "columns": [
            "MATCH_ID", "SEASON", "MATCH_DATE", "VENUE", "CITY",
            "TEAM1", "TEAM2", "TOSS_WINNER", "TOSS_DECISION",
            "WINNER", "RESULT", "PLAYER_OF_MATCH", "SOURCE_FILE"
        ],
    },
    "RAW_BALL_BY_BALL": {
        "file": BASE_DIR / "data/processed/ball_by_ball.csv",
        "columns": [
            "MATCH_ID", "SEASON", "MATCH_DATE", "INNINGS", "BALL",
            "ACTUAL_DELIVERY", "BATTING_TEAM", "BOWLING_TEAM",
            "STRIKER", "NON_STRIKER", "BOWLER", "RUNS_OFF_BAT",
            "EXTRAS", "WIDES", "NOBALLS", "BYES", "LEGBYES",
            "PENALTY", "WICKET_TYPE", "PLAYER_OUT", "SOURCE_FILE"
        ],
    },
}


def get_connection():
    """Create a Snowflake connection using environment variables."""

    required_vars = [
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_SCHEMA",
        "SNOWFLAKE_ROLE",
    ]

    missing = [key for key in required_vars if not os.getenv(key)]

    if missing:
        raise ValueError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=DATABASE,
        schema=SCHEMA,
        role=os.getenv("SNOWFLAKE_ROLE"),
        login_timeout=20,
    )


def load_table(connection, table_name, config):
    """Load one CSV file into its corresponding Snowflake table."""

    csv_path = config["file"]
    columns = config["columns"]

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    print(f"\nLoading {csv_path.name} into {table_name}...")

    df = pd.read_csv(
        csv_path,
        dtype=(
            {"ball": "string"}
            if table_name == "RAW_BALL_BY_BALL"
            else None
        ),
        low_memory=False,
    )

    # Match Snowflake column names and order explicitly.
    df.columns = [column.upper() for column in df.columns]
    df = df[columns]

    # Convert pandas missing values to SQL NULL.
    df = df.astype(object).where(pd.notna(df), None)

    expected_rows = len(df)

    success, chunks, loaded_rows, output = write_pandas(
        conn=connection,
        df=df,
        table_name=table_name,
        database=DATABASE,
        schema=SCHEMA,
        chunk_size=50000,
        compression="snappy",
        on_error="ABORT_STATEMENT",
        parallel=2,
        quote_identifiers=False,
    )

    if not success or loaded_rows != expected_rows:
        raise RuntimeError(
            f"Load failed for {table_name}. "
            f"Expected: {expected_rows}, Loaded: {loaded_rows}"
        )

    print(f"Upload successful: {table_name}")
    print(f"Rows loaded: {loaded_rows}")
    print(f"Chunks uploaded: {chunks}")

    return loaded_rows


def main():
    parser = argparse.ArgumentParser(
        description="Load IPL datasets into Snowflake."
    )

    parser.add_argument(
        "--table",
        choices=list(TABLE_CONFIG.keys()),
        help="Load only the specified table.",
    )

    args = parser.parse_args()

    selected_tables = (
        {args.table: TABLE_CONFIG[args.table]}
        if args.table
        else TABLE_CONFIG
    )

    connection = None

    try:
        print("Connecting to Snowflake...")
        connection = get_connection()

        print("Snowflake connection successful!")

        # Safety check: selected tables must be empty.
        cursor = connection.cursor()

        for table_name in selected_tables:
            cursor.execute(
                f"SELECT COUNT(*) FROM "
                f"{DATABASE}.{SCHEMA}.{table_name}"
            )

            existing_rows = cursor.fetchone()[0]

            if existing_rows != 0:
                raise RuntimeError(
                    f"{table_name} already contains "
                    f"{existing_rows:,} rows. "
                    "Stopping to prevent duplicate loading."
                )

        cursor.close()

        # Load selected tables.
        total_loaded = {}

        for table_name, config in selected_tables.items():
            total_loaded[table_name] = load_table(
                connection,
                table_name,
                config,
            )

        # Display load summary.
        print("\n========== LOAD SUMMARY ==========")

        for table_name, row_count in total_loaded.items():
            print(f"{table_name}: {row_count:,} rows")

        print("\nSnowflake ingestion completed successfully!")

    except Exception as error:
        print("\nSnowflake ingestion failed.")
        print("Error:", str(error))
        sys.exit(1)

    finally:
        if connection is not None:
            connection.close()
            print("\nSnowflake connection closed.")


if __name__ == "__main__":
    main()