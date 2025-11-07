QUERIES = {
    # Question 1
    "indian_players": """
    SELECT full_name, playing_role, batting_style, bowling_style
    FROM players
    WHERE LOWER(country) = 'india';
    """,
    
    # Question 2:
    "recent_matches": """
    SELECT 
        m.description,
        t1.name AS team1,
        t2.name AS team2,
        v.ground AS venue_name,
        v.city,
        m.start_date
    FROM matches m
    JOIN teams t1 ON m.team1_id = t1.id
    JOIN teams t2 ON m.team2_id = t2.id
    JOIN venues v ON m.venue_id = v.id
    WHERE m.start_date >= CURRENT_DATE - INTERVAL '30 days'
    ORDER BY m.start_date DESC;
    """,
    
    # Question 3:
    "top_odi_batsmen": """
    SELECT 
        p.full_name,
        SUM(bs.runs) AS total_runs,
        ROUND(AVG(bs.runs)::numeric, 2) AS batting_avg,
        SUM(CASE WHEN bs.runs >= 100 THEN 1 ELSE 0 END) AS centuries
    FROM batting_stats bs
    JOIN players p ON bs.player_id = p.id
    JOIN matches m ON bs.match_id = m.id
    WHERE LOWER(m.format) = 'odi'
    GROUP BY p.id
    ORDER BY total_runs DESC
    LIMIT 10;
    """,
    
    # Question 4:
    "large_venues": """
    SELECT 
        ground,
        city,
        'N/A' AS country,  -- Country data not in schema
        capacity
    FROM venues
    WHERE capacity > 50000
    ORDER BY capacity DESC;
    """,
    
    # Question 5:
    "team_wins": """
    SELECT 
        t.name AS team_name,
        COUNT(*) AS total_wins
    FROM matches m
    JOIN teams t ON m.winner_team_id = t.id
    WHERE m.winner_team_id IS NOT NULL
    GROUP BY t.name
    ORDER BY total_wins DESC;
    """,
    
    # Question 6:
    "players_by_role": """
    SELECT 
        COALESCE(playing_role, 'Not Specified') AS role,
        COUNT(*) AS player_count
    FROM players
    GROUP BY playing_role
    ORDER BY player_count DESC;
    """,
    
    # Question 7:
    "highest_scores_by_format": """
    SELECT 
        m.format,
        MAX(bs.runs) AS highest_score,
        p.full_name AS player_name
    FROM batting_stats bs
    JOIN matches m ON bs.match_id = m.id
    JOIN players p ON bs.player_id = p.id
    GROUP BY m.format, p.full_name
    ORDER BY highest_score DESC;
    """,
    
    # Question 8:   
    "series_2024": """
    SELECT DISTINCT
        m.series_name,
        'N/A' AS host_country,  -- Not in schema
        m.format AS match_type,
        MIN(m.start_date) AS start_date,
        COUNT(*) OVER (PARTITION BY m.series_id) AS total_matches
    FROM matches m
    WHERE EXTRACT(YEAR FROM m.start_date) = 2024
    GROUP BY m.series_id, m.series_name, m.format;
    """,
    
    # Question 9:
    "top_all_rounders": """
    WITH batting AS (
        SELECT 
            player_id,
            SUM(runs) AS total_runs
        FROM batting_stats
        GROUP BY player_id
        HAVING SUM(runs) > 1000
    ),
    bowling AS (
        SELECT 
            player_id,
            SUM(wickets) AS total_wickets
        FROM bowling_stats
        GROUP BY player_id
        HAVING SUM(wickets) > 50
    )
    SELECT 
        p.full_name,
        b.total_runs,
        w.total_wickets,
        'Multiple Formats' AS format  -- Would need match format in batting_stats for more accuracy
    FROM players p
    JOIN batting b ON p.id = b.player_id
    JOIN bowling w ON p.id = w.player_id;
    """,
    
    # Question 10:
    "recent_completed_matches": """
    SELECT 
        m.description,
        t1.name AS team1,
        t2.name AS team2,
        tw.name AS winner,
        'N/A' AS margin,  -- Margin data not in schema
        'N/A' AS victory_type,  -- Not in schema
        v.ground AS venue
    FROM matches m
    JOIN teams t1 ON m.team1_id = t1.id
    JOIN teams t2 ON m.team2_id = t2.id
    JOIN teams tw ON m.winner_team_id = tw.id
    JOIN venues v ON m.venue_id = v.id
    WHERE m.status = 'COMPLETED'
    ORDER BY m.end_date DESC
    LIMIT 20;
    """,
    
    # Question 11:
    "player_performance_by_format": """
    SELECT 
        p.full_name,
        COUNT(DISTINCT m.format) AS formats_played,
        SUM(CASE WHEN m.format = 'TEST' THEN bs.runs ELSE 0 END) AS test_runs,
        SUM(CASE WHEN m.format = 'ODI' THEN bs.runs ELSE 0 END) AS odi_runs,
        SUM(CASE WHEN m.format = 'T20' THEN bs.runs ELSE 0 END) AS t20_runs,
        ROUND(AVG(bs.runs)::numeric, 2) AS overall_avg
    FROM players p
    JOIN batting_stats bs ON p.id = bs.player_id
    JOIN matches m ON bs.match_id = m.id
    GROUP BY p.id
    HAVING COUNT(DISTINCT m.format) >= 2;
    """,
    
    # Question 12:
    "home_away_performance": """
    -- Note: This is a simplified version as venue country is not in schema
    SELECT 
        t.name AS team,
        COUNT(CASE WHEN m.team1_id = t.id OR m.team2_id = t.id THEN 1 END) AS total_matches,
        COUNT(CASE WHEN m.winner_team_id = t.id THEN 1 END) AS total_wins,
        ROUND(COUNT(CASE WHEN m.winner_team_id = t.id THEN 1 END) * 100.0 / 
              NULLIF(COUNT(CASE WHEN m.team1_id = t.id OR m.team2_id = t.id THEN 1 END), 0), 2) AS win_percentage
    FROM teams t
    LEFT JOIN matches m ON t.id = m.team1_id OR t.id = m.team2_id
    GROUP BY t.name
    ORDER BY win_percentage DESC;
    """,
    
    # Question 13:
    "big_partnerships": """
    WITH partnerships AS (
        SELECT 
            bs1.match_id,
            bs1.innings_id,
            p1.full_name AS player1,
            p2.full_name AS player2,
            bs1.runs + bs2.runs AS partnership_runs,
            ROW_NUMBER() OVER (PARTITION BY bs1.match_id, bs1.innings_id ORDER BY bs1.runs + bs2.runs DESC) as rn
        FROM batting_stats bs1
        JOIN batting_stats bs2 ON bs1.match_id = bs2.match_id 
            AND bs1.innings_id = bs2.innings_id
            AND bs1.player_id < bs2.player_id
        JOIN players p1 ON bs1.player_id = p1.id
        JOIN players p2 ON bs2.player_id = p2.id
        WHERE bs1.runs + bs2.runs >= 100
    )
    SELECT 
        match_id,
        innings_id,
        player1,
        player2,
        partnership_runs
    FROM partnerships
    WHERE rn = 1
    ORDER BY partnership_runs DESC;
    """,
    
    # Question 14:      
    "venue_bowling_performance": """
    WITH venue_bowling AS (
        SELECT 
            p.id AS player_id,
            p.full_name,
            v.ground,
            COUNT(DISTINCT m.id) AS matches_played,
            SUM(b.wickets) AS total_wickets,
            ROUND(AVG(b.economy)::numeric, 2) AS avg_economy,
            SUM(b.overs) AS total_overs
        FROM players p
        JOIN bowling_stats b ON p.id = b.player_id
        JOIN matches m ON b.match_id = m.id
        JOIN venues v ON m.venue_id = v.id
        WHERE b.overs >= 4  -- At least 4 overs per match
        GROUP BY p.id, p.full_name, v.ground
        HAVING COUNT(DISTINCT m.id) >= 3  -- At least 3 matches at venue
    )
    SELECT *
    FROM venue_bowling
    ORDER BY avg_economy ASC, total_wickets DESC;
    """,
    
    # Question 15:
    "player_performance_close_matches": """
        SELECT p.full_name,
        ROUND(AVG(b.runs),2) AS avg_runs,
        COUNT(*) AS total_close_matches,
        SUM(CASE WHEN m.winner_team_id = (CASE WHEN m.team1_id=p.team_id THEN m.team1_id ELSE m.team2_id END) THEN 1 ELSE 0 END) AS wins_in_close_matches
    FROM batting_stats b
    JOIN players p ON b.player_id = p.id
    JOIN matches m ON b.match_id = m.id
    WHERE (m.status ILIKE '%won by % run%' AND CAST(split_part(m.status,' ',3) AS INT) < 50)
    OR (m.status ILIKE '%won by % wicket%' AND CAST(split_part(m.status,' ',3) AS INT) < 5)
    GROUP BY p.full_name;
    """,
    
    # Question 16:
    "yearly_batting_performance": """
    SELECT 
        p.full_name,
        EXTRACT(YEAR FROM m.start_date) AS year,
        ROUND(AVG(bs.runs)::numeric, 2) AS avg_runs,
        ROUND(AVG(bs.strike_rate)::numeric, 2) AS avg_strike_rate
    FROM players p
    JOIN batting_stats bs ON p.id = bs.player_id
    JOIN matches m ON bs.match_id = m.id
    WHERE m.start_date >= '2020-01-01'
    GROUP BY p.full_name, EXTRACT(YEAR FROM m.start_date)
    HAVING COUNT(*) >= 5
    ORDER BY p.full_name, year;
    """,

    # Question 17:
    "toss_advantage": """
    -- Note: Requires toss_winner and toss_decision columns in matches
    SELECT 
        toss_decision,
        ROUND(SUM(CASE WHEN m.winner_team_id = m.toss_winner_team_id THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS win_percentage
    FROM matches m
    WHERE m.toss_winner_team_id IS NOT NULL
    GROUP BY toss_decision;
    """,

    # Question 18:
    "economical_bowlers_limited_overs": """
    SELECT 
        p.full_name,
        COUNT(DISTINCT m.id) AS matches_played,
        SUM(b.wickets) AS total_wickets,
        ROUND(SUM(b.runs_conceded)::numeric / NULLIF(SUM(b.overs),0), 2) AS economy_rate
    FROM players p
    JOIN bowling_stats b ON p.id = b.player_id
    JOIN matches m ON b.match_id = m.id
    WHERE m.format IN ('ODI','T20')
    GROUP BY p.id, p.full_name
    HAVING COUNT(DISTINCT m.id) >= 10
    ORDER BY economy_rate ASC, total_wickets DESC;
    """,

    # Question 19:
    "consistent_batsmen": """
    SELECT 
        p.full_name,
        ROUND(AVG(b.runs)::numeric, 2) AS avg_runs,
        ROUND(STDDEV_POP(b.runs)::numeric, 2) AS run_stddev,
        COUNT(*) AS innings_played
    FROM players p
    JOIN batting_stats b ON p.id = b.player_id
    JOIN matches m ON b.match_id = m.id
    WHERE b.balls >= 10 AND m.start_date >= '2022-01-01'
    GROUP BY p.full_name
    HAVING COUNT(*) >= 5
    ORDER BY run_stddev ASC, avg_runs DESC;
    """,

    # Question 20:
    "matches_and_avg_by_format": """
    SELECT 
        p.full_name,
        SUM(CASE WHEN m.format = 'TEST' THEN 1 ELSE 0 END) AS test_matches,
        SUM(CASE WHEN m.format = 'ODI' THEN 1 ELSE 0 END) AS odi_matches,
        SUM(CASE WHEN m.format = 'T20' THEN 1 ELSE 0 END) AS t20_matches,
        ROUND(AVG(CASE WHEN m.format = 'TEST' THEN b.runs END)::numeric, 2) AS test_avg,
        ROUND(AVG(CASE WHEN m.format = 'ODI' THEN b.runs END)::numeric, 2) AS odi_avg,
        ROUND(AVG(CASE WHEN m.format = 'T20' THEN b.runs END)::numeric, 2) AS t20_avg
    FROM players p
    JOIN batting_stats b ON p.id = b.player_id
    JOIN matches m ON b.match_id = m.id
    GROUP BY p.full_name
    HAVING (SUM(CASE WHEN m.format='TEST' THEN 1 ELSE 0 END) +
            SUM(CASE WHEN m.format='ODI' THEN 1 ELSE 0 END) +
            SUM(CASE WHEN m.format='T20' THEN 1 ELSE 0 END)) >= 20;
    """,

    # Question 21:
    "player_performance_ranking": """
    -- Note: assumes catches and stumpings columns exist in players or stats
    SELECT 
        p.full_name,
        m.format,
        (SUM(b.runs) * 0.01 + AVG(b.runs)::numeric * 0.5 + AVG(b.strike_rate)::numeric * 0.3) +
        (SUM(w.wickets) * 2 + (50 - AVG(NULLIF(w.runs_conceded::numeric / NULLIF(w.wickets,0),0))) * 0.5 + ((6 - AVG(w.economy)) * 2)) +
        (COALESCE(SUM(p.catches),0) * 3 + COALESCE(SUM(p.stumpings),0) * 5) AS total_points
    FROM players p
    LEFT JOIN batting_stats b ON p.id = b.player_id
    LEFT JOIN bowling_stats w ON p.id = w.player_id
    JOIN matches m ON b.match_id = m.id
    GROUP BY p.full_name, m.format
    ORDER BY total_points DESC;
    """,

    # Question 22:
    "head_to_head_analysis": """
    SELECT 
        t1.name AS team1,
        t2.name AS team2,
        COUNT(*) AS total_matches,
        SUM(CASE WHEN m.winner_team_id = t1.id THEN 1 ELSE 0 END) AS team1_wins,
        SUM(CASE WHEN m.winner_team_id = t2.id THEN 1 ELSE 0 END) AS team2_wins,
        ROUND(SUM(CASE WHEN m.winner_team_id = t1.id THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS team1_win_pct,
        ROUND(SUM(CASE WHEN m.winner_team_id = t2.id THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS team2_win_pct
    FROM matches m
    JOIN teams t1 ON m.team1_id = t1.id
    JOIN teams t2 ON m.team2_id = t2.id
    WHERE m.start_date >= CURRENT_DATE - INTERVAL '3 years'
    GROUP BY t1.name, t2.name
    HAVING COUNT(*) >= 5;
    """,

    # Question 23:
    "recent_form_analysis": """
    WITH last_matches AS (
        SELECT 
            b.player_id,
            b.runs,
            b.strike_rate,
            ROW_NUMBER() OVER (PARTITION BY b.player_id ORDER BY m.start_date DESC) AS rn
        FROM batting_stats b
        JOIN matches m ON b.match_id = m.id
    )
    SELECT 
        p.full_name,
        ROUND(AVG(CASE WHEN rn <= 5 THEN runs END)::numeric, 2) AS avg_last5,
        ROUND(AVG(CASE WHEN rn <= 10 THEN runs END)::numeric, 2) AS avg_last10,
        ROUND(AVG(CASE WHEN rn <= 10 THEN strike_rate END)::numeric, 2) AS strike_rate_trend,
        SUM(CASE WHEN runs >= 50 AND rn <= 10 THEN 1 ELSE 0 END) AS fifties_last10,
        ROUND(STDDEV_POP(CASE WHEN rn <= 10 THEN runs END)::numeric, 2) AS consistency
    FROM last_matches l
    JOIN players p ON l.player_id = p.id
    WHERE rn <= 10
    GROUP BY p.full_name;
    """,

    # Question 24:
    "successful_partnerships": """
    SELECT 
        p1.full_name AS player1,
        p2.full_name AS player2,
        AVG(b1.runs + b2.runs) AS avg_partnership,
        COUNT(*) FILTER (WHERE b1.runs + b2.runs >= 50) AS fifty_plus_partnerships,
        MAX(b1.runs + b2.runs) AS highest_partnership
    FROM batting_stats b1
    JOIN batting_stats b2 ON b1.match_id=b2.match_id AND b1.innings_id=b2.innings_id AND ABS(b1.batting_order - b2.batting_order)=1
    JOIN players p1 ON b1.player_id=p1.id
    JOIN players p2 ON b2.player_id=p2.id
    GROUP BY p1.full_name, p2.full_name
    HAVING COUNT(*) >= 5
    ORDER BY avg_partnership DESC;
    """,

    # Question 25:
    "performance_evolution": """
    WITH quarterly AS (
        SELECT 
            p.id AS player_id,
            p.full_name,
            DATE_TRUNC('quarter', m.start_date) AS quarter,
            AVG(b.runs) AS avg_runs,
            AVG(b.strike_rate) AS avg_sr,
            COUNT(*) AS matches_played
        FROM players p
        JOIN batting_stats b ON p.id = b.player_id
        JOIN matches m ON b.match_id = m.id
        GROUP BY p.id, p.full_name, DATE_TRUNC('quarter', m.start_date)
        HAVING COUNT(*) >= 3
    )
    SELECT 
        player_id,
        full_name,
        quarter,
        avg_runs,
        avg_sr,
        LAG(avg_runs) OVER (PARTITION BY player_id ORDER BY quarter) AS prev_runs,
        LAG(avg_sr) OVER (PARTITION BY player_id ORDER BY quarter) AS prev_sr
    FROM quarterly
    WHERE (SELECT COUNT(DISTINCT quarter) FROM quarterly q2 WHERE q2.player_id=quarterly.player_id) >= 6
    ORDER BY full_name, quarter;
    """,

}

def run_query(query_name, session):
    """Helper function to run a query by name"""
    if query_name in QUERIES:
        return session.execute(text(QUERIES[query_name])).fetchall()
    return None