import pandas as pd
import streamlit as st

from snowflake_connection import get_snowflake_connection


@st.cache_data(ttl=300, show_spinner=False)
def load_query(query):
    """Execute a read-only analytics query and return a DataFrame."""

    connection = get_snowflake_connection()

    try:
        cursor = connection.cursor()
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            columns = [column[0] for column in cursor.description]
            return pd.DataFrame(rows, columns=columns)
        finally:
            cursor.close()
    finally:
        connection.close()


def get_overview():
    return load_query("""
        SELECT
            COUNT(*) AS TOTAL_MATCHES,
            COUNT(DISTINCT SEASON) AS TOTAL_SEASONS,
            COUNT(DISTINCT TEAM1) AS TOTAL_TEAMS,
            COUNT(DISTINCT PLAYER_OF_MATCH) AS PLAYER_OF_MATCH_COUNT
        FROM FACT_MATCH_SUMMARY
    """)


def get_team_performance():
    return load_query("""
        SELECT
            WINNER AS TEAM,
            COUNT(*) AS MATCHES_WON
        FROM FACT_MATCH_SUMMARY
        WHERE WINNER IS NOT NULL
        GROUP BY WINNER
        ORDER BY MATCHES_WON DESC
    """)


def get_top_batters(limit=10):
    return load_query(f"""
        SELECT
            PLAYER_NAME,
            MATCHES_PLAYED,
            TOTAL_RUNS,
            BATTING_AVERAGE,
            STRIKE_RATE,
            FOURS,
            SIXES
        FROM FACT_BATTING_SUMMARY
        ORDER BY TOTAL_RUNS DESC
        LIMIT {int(limit)}
    """)


def get_top_bowlers(limit=10):
    return load_query(f"""
        SELECT
            PLAYER_NAME,
            MATCHES_PLAYED,
            WICKETS,
            ECONOMY,
            BOWLING_AVERAGE,
            BOWLING_STRIKE_RATE
        FROM FACT_BOWLING_SUMMARY
        ORDER BY WICKETS DESC
        LIMIT {int(limit)}
    """)


def get_season_performance():
    return load_query("""
        SELECT
            SEASON,
            COUNT(*) AS TOTAL_MATCHES
        FROM FACT_MATCH_SUMMARY
        GROUP BY SEASON
        ORDER BY SEASON
    """)


def get_venue_performance():
    return load_query("""
        SELECT
            VENUE,
            COUNT(*) AS TOTAL_MATCHES
        FROM IPL_ANALYTICS_DB.RAW.RAW_MATCHES
        WHERE VENUE IS NOT NULL
        GROUP BY VENUE
        ORDER BY TOTAL_MATCHES DESC
        LIMIT 10
    """)


def get_super_over_summary():
    return load_query("""
        SELECT
            SEASON,
            COUNT(DISTINCT MATCH_ID) AS SUPER_OVER_MATCHES,
            AVG(TOTAL_RUNS) AS AVG_SUPER_OVER_RUNS
        FROM FACT_SUPER_OVER_SUMMARY
        GROUP BY SEASON
        ORDER BY SEASON
    """)
