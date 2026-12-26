USE DATABASE IPL_ANALYTICS_DB;
USE SCHEMA ANALYTICS;

CREATE OR REPLACE VIEW VW_VENUE_NAME_MAPPING AS

SELECT
    VENUE AS ORIGINAL_VENUE,
    CITY AS ORIGINAL_CITY,

    CASE
        WHEN VENUE IN (
            'Feroz Shah Kotla, Delhi',
            'Arun Jaitley Stadium'
        ) THEN 'Arun Jaitley Stadium'

        WHEN VENUE IN (
            'M Chinnaswamy Stadium, Bangalore',
            'M Chinnaswamy Stadium, Bengaluru'
        ) THEN 'M Chinnaswamy Stadium'

        WHEN VENUE IN (
            'Sardar Patel Stadium, Motera, Ahmedabad',
            'Narendra Modi Stadium, Ahmedabad'
        ) THEN 'Narendra Modi Stadium'

        WHEN VENUE IN (
            'Punjab Cricket Association Stadium, Mohali, Chandigarh',
            'Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh'
        ) THEN 'Punjab Cricket Association IS Bindra Stadium'

        WHEN VENUE IN (
            'Subrata Roy Sahara Stadium, Pune',
            'Maharashtra Cricket Association Stadium, Pune'
        ) THEN 'Maharashtra Cricket Association Stadium'

        ELSE VENUE
    END AS STANDARD_VENUE,

    CASE
        WHEN CITY = 'Bangalore' THEN 'Bengaluru'
        WHEN VENUE = 'Dr DY Patil Sports Academy, Navi Mumbai' THEN 'Navi Mumbai'
        WHEN VENUE = 'Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh'
            THEN 'New Chandigarh'
        WHEN CITY IS NULL AND VENUE = 'Dubai International Cricket Stadium' THEN 'Dubai'
        WHEN CITY IS NULL AND VENUE = 'Sharjah Cricket Stadium' THEN 'Sharjah'
        ELSE CITY
    END AS STANDARD_CITY

FROM IPL_ANALYTICS_DB.TRANSFORM.STG_MATCHES
WHERE VENUE IS NOT NULL;
