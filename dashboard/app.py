import plotly.express as px
import streamlit as st

from queries import (
    get_overview,
    get_team_performance,
    get_top_batters,
    get_top_bowlers,
    get_season_performance,
    get_venue_performance,
    get_super_over_summary,
)


st.set_page_config(
    page_title="IPL Cricket Analytics",
    page_icon="🏏",
    layout="wide",
)

# -------------------- CUSTOM STYLING --------------------

st.markdown("""
<style>
    .stApp {
        background: #101a15;
        color: #e8f1eb;
    }

    [data-testid="stHeader"] {
        background: #101a15;
    }

    [data-testid="stSidebar"] {
        background: #0b1711;
        border-right: 1px solid #263b2e;
    }

    [data-testid="stSidebar"] * {
        color: #e8f1eb;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 10px;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #1d3025;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #f0f5f1 !important;
        font-weight: 700;
    }

    p, label, [data-testid="stCaptionContainer"] {
        color: #a9b9ae;
    }

    [data-testid="stMetric"] {
        background: #1a2920;
        border: 1px solid #2b4433;
        padding: 22px;
        border-radius: 14px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.18);
    }

    [data-testid="stMetricLabel"] {
        color: #a9b9ae !important;
    }

    [data-testid="stMetricValue"] {
        color: #36c879 !important;
        font-weight: 750;
    }

    [data-testid="stPlotlyChart"] {
        background: #18251e;
        border: 1px solid #2b4433;
        border-radius: 14px;
        padding: 12px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #2b4433;
        border-radius: 12px;
    }

    .stButton > button {
        background: #16804a;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background: #20a45f;
        color: white;
        border: none;
    }

    [data-testid="stSelectbox"] {
        background: #1a2920;
    }

    hr {
        border-color: #2b4433;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# -------------------- HEADER --------------------

st.title("🏏 IPL Cricket Analytics")
st.caption(
    "Explore IPL history through data-driven insights | "
    "Powered by Snowflake, Python and Streamlit"
)

st.sidebar.title("🏏 IPL Analytics")
st.sidebar.caption("CRICKET DATA PLATFORM")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Team Analysis",
        "Batting Analysis",
        "Bowling Analysis",
        "Season Trends",
        "Venue Analysis",
        "Super Over Insights",
    ],
)

if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()


# -------------------- OVERVIEW --------------------

if page == "Overview":
    st.header("Tournament Overview")

    overview = get_overview().iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Matches", f"{int(overview['TOTAL_MATCHES']):,}")
    c2.metric("IPL Seasons", int(overview["TOTAL_SEASONS"]))
    c3.metric("Teams", int(overview["TOTAL_TEAMS"]))
    c4.metric(
        "Player of Match Winners",
        int(overview["PLAYER_OF_MATCH_COUNT"]),
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Matches by Season")
        seasons = get_season_performance()

        fig = px.bar(
            seasons,
            x="SEASON",
            y="TOTAL_MATCHES",
            color_discrete_sequence=["#16804a"],
        )
        fig.update_layout(
            template="plotly_dark",
            xaxis_tickangle=-45,
            margin=dict(l=15, r=15, t=25, b=15),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Top Teams by Wins")
        teams = get_team_performance().head(10)

        fig = px.bar(
            teams.sort_values("MATCHES_WON"),
            x="MATCHES_WON",
            y="TEAM",
            orientation="h",
            color_discrete_sequence=["#16804a"],
        )
        fig.update_layout(
            template="plotly_dark",
            margin=dict(l=15, r=15, t=25, b=15),
        )
        st.plotly_chart(fig, use_container_width=True)


# -------------------- TEAM ANALYSIS --------------------

elif page == "Team Analysis":
    st.header("🏆 Team Performance")

    teams = get_team_performance()

    fig = px.bar(
        teams,
        x="TEAM",
        y="MATCHES_WON",
        color_discrete_sequence=["#16804a"],
    )
    fig.update_layout(template="plotly_dark", xaxis_tickangle=-45)

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(teams, use_container_width=True, hide_index=True)


# -------------------- BATTING ANALYSIS --------------------

elif page == "Batting Analysis":
    st.header("🏏 Batting Performance")

    batters = get_top_batters(20)

    metric = st.selectbox(
        "Rank players by",
        ["TOTAL_RUNS", "BATTING_AVERAGE", "STRIKE_RATE", "SIXES", "FOURS"],
    )

    ranked = batters.sort_values(metric, ascending=False)

    fig = px.bar(
        ranked.head(10).sort_values(metric),
        x=metric,
        y="PLAYER_NAME",
        orientation="h",
        color_discrete_sequence=["#16804a"],
    )
    fig.update_layout(template="plotly_dark")

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(ranked, use_container_width=True, hide_index=True)


# -------------------- BOWLING ANALYSIS --------------------

elif page == "Bowling Analysis":
    st.header("🎯 Bowling Performance")

    bowlers = get_top_bowlers(20)

    metric = st.selectbox(
        "Rank bowlers by",
        ["WICKETS", "ECONOMY", "BOWLING_AVERAGE", "BOWLING_STRIKE_RATE"],
    )

    ranked = bowlers.sort_values(
        metric,
        ascending=metric == "ECONOMY",
    )

    fig = px.bar(
        ranked.head(10).sort_values(metric),
        x=metric,
        y="PLAYER_NAME",
        orientation="h",
        color_discrete_sequence=["#16804a"],
    )
    fig.update_layout(template="plotly_dark")

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(ranked, use_container_width=True, hide_index=True)


# -------------------- SEASON TRENDS --------------------

elif page == "Season Trends":
    st.header("📅 Season-wise Trends")

    seasons = get_season_performance()

    fig = px.line(
        seasons,
        x="SEASON",
        y="TOTAL_MATCHES",
        markers=True,
        color_discrete_sequence=["#16804a"],
    )
    fig.update_layout(template="plotly_dark", xaxis_tickangle=-45)

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(seasons, use_container_width=True, hide_index=True)


# -------------------- VENUE ANALYSIS --------------------

elif page == "Venue Analysis":
    st.header("🏟️ Venue Performance")

    venues = get_venue_performance()

    fig = px.bar(
        venues.sort_values("TOTAL_MATCHES"),
        x="TOTAL_MATCHES",
        y="VENUE",
        orientation="h",
        color_discrete_sequence=["#16804a"],
    )
    fig.update_layout(template="plotly_dark")

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(venues, use_container_width=True, hide_index=True)


# -------------------- SUPER OVER INSIGHTS --------------------

elif page == "Super Over Insights":
    st.header("⚡ Super Over Analysis")

    super_overs = get_super_over_summary()

    c1, c2 = st.columns(2)

    c1.metric(
        "Super Over Matches",
        int(super_overs["SUPER_OVER_MATCHES"].sum()),
    )

    c2.metric(
        "Average Super Over Runs",
        round(super_overs["AVG_SUPER_OVER_RUNS"].mean(), 2),
    )

    fig = px.bar(
        super_overs,
        x="SEASON",
        y="SUPER_OVER_MATCHES",
        color_discrete_sequence=["#16804a"],
    )
    fig.update_layout(template="plotly_dark", xaxis_tickangle=-45)

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(super_overs, use_container_width=True, hide_index=True)


# -------------------- FOOTER --------------------

st.divider()
st.caption(
    "IPL Cricket Analytics | Snowflake Data Warehouse | "
    "Built with Python, Streamlit and Plotly"
)
