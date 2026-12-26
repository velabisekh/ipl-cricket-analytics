USE DATABASE IPL_ANALYTICS_DB;
USE SCHEMA ANALYTICS;

CREATE OR REPLACE VIEW VW_TEAM_NAME_MAPPING AS

SELECT
    TEAM_NAME AS ORIGINAL_TEAM_NAME,

    CASE
        WHEN TEAM_NAME IN (
            'Delhi Daredevils',
            'Delhi Capitals'
        ) THEN 'Delhi Capitals'

        WHEN TEAM_NAME IN (
            'Kings XI Punjab',
            'Punjab Kings'
        ) THEN 'Punjab Kings'

        WHEN TEAM_NAME IN (
            'Royal Challengers Bangalore',
            'Royal Challengers Bengaluru'
        ) THEN 'Royal Challengers Bengaluru'

        WHEN TEAM_NAME IN (
            'Rising Pune Supergiant',
            'Rising Pune Supergiants'
        ) THEN 'Rising Pune Supergiants'

        ELSE TEAM_NAME
    END AS STANDARD_TEAM_NAME

FROM (
    SELECT TEAM1 AS TEAM_NAME
    FROM FACT_MATCH_SUMMARY

    UNION

    SELECT TEAM2 AS TEAM_NAME
    FROM FACT_MATCH_SUMMARY
);
