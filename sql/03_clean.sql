-- Analysis views: v_bank_quarter (ratios) and v_cross_section (crisis vs placebo).
USE svb_project;
GO

-- one row per bank-quarter, all the ratios
CREATE OR ALTER VIEW v_bank_quarter AS
SELECT
    CERT,
    NAMEFULL,
    STALP,
    CONVERT(date, REPDTE, 112)                                   AS qdate,
    -- 0 = Dec 2022, last report before SVB
    DATEDIFF(QUARTER, '2022-12-31', CONVERT(date, REPDTE, 112))  AS event_time,
    DEP,
    LOG(CAST(NULLIF(DEP, 0) AS FLOAT))                           AS log_dep,
    CASE WHEN DEPUNINS > DEP THEN 100.0                          -- 6 bad rows
         ELSE 100.0 * DEPUNINS / NULLIF(DEP, 0) END              AS uninsured_share,
    LOG(CAST(NULLIF(ASSET, 0) AS FLOAT))                         AS log_assets,
    100.0 * EQ      / NULLIF(ASSET, 0)                            AS equity_ratio,
    100.0 * LNLSNET / NULLIF(ASSET, 0)                            AS loans_ratio,
    100.0 * SC      / NULLIF(ASSET, 0)                            AS securities_ratio,
    ROA                                                          AS roa,
    100.0 * ((SCHA - SCHF) + (SCAA - SCAF)) / NULLIF(EQ, 0)      AS unrealized_loss_to_equity
FROM banks_raw
WHERE DEP > 0 AND ASSET > 0 AND EQ > 0;
GO

-- crisis window (Dec22->Mar23) vs same window a year earlier
CREATE OR ALTER VIEW v_cross_section AS
WITH periods AS (
    SELECT 'crisis'  AS period, CAST('2022-12-31' AS date) AS d_before, CAST('2023-03-31' AS date) AS d_after
    UNION ALL
    SELECT 'placebo',           CAST('2021-12-31' AS date),             CAST('2022-03-31' AS date)
),
base AS (
    SELECT
        p.period,
        b.CERT, b.NAMEFULL, b.STALP,
        -- NULL if the bank disappeared during the window
        CASE WHEN a.DEP IS NULL THEN NULL
             ELSE 100.0 * (a.DEP - b.DEP) / b.DEP END   AS dep_growth,
        b.uninsured_share,
        b.log_assets,
        b.equity_ratio,
        b.loans_ratio,
        b.securities_ratio,
        b.roa,
        b.unrealized_loss_to_equity,
        CASE WHEN a.CERT IS NULL THEN 0 ELSE 1 END       AS survived
    FROM periods p
    JOIN      v_bank_quarter b ON b.qdate = p.d_before
    LEFT JOIN banks_raw      a ON a.CERT  = b.CERT
                              AND CONVERT(date, a.REPDTE, 112) = p.d_after
),
cutoffs AS (
    -- p1/p99 per window
    SELECT DISTINCT
        period,
        PERCENTILE_CONT(0.01) WITHIN GROUP (ORDER BY dep_growth)                OVER (PARTITION BY period) AS y_p01,
        PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY dep_growth)                OVER (PARTITION BY period) AS y_p99,
        PERCENTILE_CONT(0.01) WITHIN GROUP (ORDER BY unrealized_loss_to_equity) OVER (PARTITION BY period) AS l_p01,
        PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY unrealized_loss_to_equity) OVER (PARTITION BY period) AS l_p99
    FROM base
)
SELECT
    b.*,
    CASE WHEN b.dep_growth < c.y_p01 THEN c.y_p01
         WHEN b.dep_growth > c.y_p99 THEN c.y_p99
         ELSE b.dep_growth END                                     AS dep_growth_w,
    CASE WHEN b.unrealized_loss_to_equity < c.l_p01 THEN c.l_p01
         WHEN b.unrealized_loss_to_equity > c.l_p99 THEN c.l_p99
         ELSE b.unrealized_loss_to_equity END                      AS unrealized_loss_w,
    CASE WHEN b.dep_growth < c.y_p01 OR b.dep_growth > c.y_p99
         THEN 1 ELSE 0 END                                         AS y_outlier
FROM base b
JOIN cutoffs c ON c.period = b.period;
GO

-- crisis 4683 (4650 survive), placebo 4838 (4793)
SELECT period, COUNT(*) AS nb_banks, SUM(survived) AS nb_survived
FROM v_cross_section
GROUP BY period;

-- before/after winsorizing
SELECT period,
       AVG(dep_growth)   AS mean_y,   STDEV(dep_growth)   AS sd_y,   MAX(dep_growth)   AS max_y,
       AVG(dep_growth_w) AS mean_y_w, STDEV(dep_growth_w) AS sd_y_w, MAX(dep_growth_w) AS max_y_w,
       SUM(y_outlier)    AS nb_outliers
FROM v_cross_section
WHERE survived = 1
GROUP BY period;
-- crisis max goes 4269 -> 23.7 (mergers), sd 63 -> 5.7
