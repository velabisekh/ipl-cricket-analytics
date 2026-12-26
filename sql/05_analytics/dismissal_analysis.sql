-- ==========================================
-- IPL Dismissal Analysis
-- ==========================================

-- 1. Wicket Type Distribution
SELECT
    WICKET_TYPE,
    COUNT(*) AS DISMISSAL_COUNT
FROM IPL_ANALYTICS_DB.TRANSFORM.STG_BALL_BY_BALL
WHERE INNINGS IN (1, 2)
  AND WICKET_TYPE IS NOT NULL
GROUP BY WICKET_TYPE
ORDER BY DISMISSAL_COUNT DESC;


-- 2. Dismissal Category Distribution
SELECT
    CASE
        WHEN WICKET_TYPE IN (
            'caught', 'bowled', 'lbw',
            'caught and bowled', 'stumped', 'hit wicket'
        ) THEN 'BOWLER-CREDIT'
        WHEN WICKET_TYPE IN (
            'run out', 'retired out', 'obstructing the field'
        ) THEN 'NON-BOWLER-CREDIT'
        WHEN WICKET_TYPE = 'retired hurt'
            THEN 'RETIRED HURT'
        ELSE 'OTHER'
    END AS DISMISSAL_CATEGORY,
    COUNT(*) AS DISMISSAL_COUNT
FROM IPL_ANALYTICS_DB.TRANSFORM.STG_BALL_BY_BALL
WHERE INNINGS IN (1, 2)
  AND WICKET_TYPE IS NOT NULL
GROUP BY DISMISSAL_CATEGORY
ORDER BY DISMISSAL_COUNT DESC;


-- 3. Top 10 Most Dismissed Players
SELECT
    PLAYER_OUT,
    COUNT(*) AS TIMES_DISMISSED
FROM IPL_ANALYTICS_DB.TRANSFORM.STG_BALL_BY_BALL
WHERE INNINGS IN (1, 2)
  AND PLAYER_OUT IS NOT NULL
  AND WICKET_TYPE <> 'retired hurt'
GROUP BY PLAYER_OUT
ORDER BY TIMES_DISMISSED DESC, PLAYER_OUT
LIMIT 10;


-- 4. Top 10 Bowlers by Credited Wickets
SELECT
    BOWLER,
    COUNT(*) AS WICKETS
FROM IPL_ANALYTICS_DB.TRANSFORM.STG_BALL_BY_BALL
WHERE INNINGS IN (1, 2)
  AND WICKET_TYPE IN (
      'caught',
      'bowled',
      'lbw',
      'caught and bowled',
      'stumped',
      'hit wicket'
  )
  AND BOWLER IS NOT NULL
GROUP BY BOWLER
ORDER BY WICKETS DESC, BOWLER
LIMIT 10;
