-- Main panel for the regressions: bank x quarter, 2020Q2-2023Q4.
-- growth = 100 * log change; insured = DEP - DEPUNINS.
-- X and controls kept both at Dec 2022 and lagged one quarter.
USE svb_project;
GO

CREATE OR ALTER VIEW v_growth_panel AS
WITH q AS (
    SELECT
        b.CERT, b.NAMEFULL, b.STALP,
        CONVERT(date, b.REPDTE, 112)                                   AS qdate,
        b.DEP, b.ASSET,
        CASE WHEN b.DEPUNINS > b.DEP THEN b.DEP                        -- same 6 rows as in 02
             WHEN b.DEPUNINS < 0     THEN 0
             ELSE b.DEPUNINS END                                       AS unins,
        v.uninsured_share, v.log_assets, v.equity_ratio, v.loans_ratio,
        v.securities_ratio, v.roa, v.unrealized_loss_to_equity
    FROM banks_raw b
    JOIN v_bank_quarter v
      ON v.CERT = b.CERT AND v.qdate = CONVERT(date, b.REPDTE, 112)
),
l AS (
    SELECT q.*,
        q.DEP - q.unins                                                AS ins,
        LAG(q.qdate)           OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS qdate_lag,
        LAG(q.DEP)             OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS dep_lag,
        LAG(q.unins)           OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS unins_lag,
        LAG(q.DEP - q.unins)   OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS ins_lag,
        LAG(q.ASSET)           OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS asset_lag,
        LAG(q.uninsured_share) OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS x_lag,
        LAG(q.log_assets)      OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS log_assets_lag,
        LAG(q.equity_ratio)    OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS equity_ratio_lag,
        LAG(q.loans_ratio)     OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS loans_ratio_lag,
        LAG(q.securities_ratio) OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS securities_ratio_lag,
        LAG(q.roa)             OVER (PARTITION BY q.CERT ORDER BY q.qdate) AS roa_lag
    FROM q
),
dec22 AS (
    SELECT CERT,
           uninsured_share           AS x_dec22,
           log_assets                AS log_assets_dec22,
           equity_ratio              AS equity_ratio_dec22,
           loans_ratio               AS loans_ratio_dec22,
           securities_ratio          AS securities_ratio_dec22,
           roa                       AS roa_dec22,
           unrealized_loss_to_equity AS loss_dec22,
           CASE WHEN ASSET > 1000000 THEN 1 ELSE 0 END AS large_dec22   -- > $1bn
    FROM q
    WHERE qdate = '2022-12-31'
)
SELECT
    l.CERT, l.NAMEFULL, l.STALP, l.qdate,
    DATEDIFF(QUARTER, '2022-12-31', l.qdate)                            AS event_time,
    DATEPART(QUARTER, l.qdate)                                          AS quarter_of_year,
    -- log(0) -> NULL
    100.0 * (LOG(CAST(l.DEP AS FLOAT)) - LOG(CAST(l.dep_lag AS FLOAT)))   AS dep_growth,
    CASE WHEN l.unins > 0 AND l.unins_lag > 0
         THEN 100.0 * (LOG(CAST(l.unins AS FLOAT)) - LOG(CAST(l.unins_lag AS FLOAT))) END AS unins_growth,
    CASE WHEN l.ins > 0 AND l.ins_lag > 0
         THEN 100.0 * (LOG(CAST(l.ins AS FLOAT)) - LOG(CAST(l.ins_lag AS FLOAT))) END     AS ins_growth,
    100.0 * (LOG(CAST(l.ASSET AS FLOAT)) - LOG(CAST(l.asset_lag AS FLOAT))) AS asset_growth,
    l.x_lag, l.log_assets_lag, l.equity_ratio_lag, l.loans_ratio_lag,
    l.securities_ratio_lag, l.roa_lag,
    d.x_dec22, d.log_assets_dec22, d.equity_ratio_dec22, d.loans_ratio_dec22,
    d.securities_ratio_dec22, d.roa_dec22, d.loss_dec22, d.large_dec22
FROM l
JOIN dec22 d ON d.CERT = l.CERT
WHERE DATEDIFF(QUARTER, l.qdate_lag, l.qdate) = 1;  -- skip gaps in reporting
GO

-- 69,669 rows; Mar 2023: 4,649 banks, mean uninsured growth -4.38
SELECT qdate, COUNT(*) AS nb_rows,
       AVG(dep_growth)   AS mean_dep_growth,
       AVG(unins_growth) AS mean_unins_growth,
       AVG(ins_growth)   AS mean_ins_growth
FROM v_growth_panel
GROUP BY qdate
ORDER BY qdate;

-- -> data/banks_growth_panel.csv
SELECT * FROM v_growth_panel ORDER BY CERT, qdate;
