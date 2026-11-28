-- Deposit path by uninsured-share quartile, relative to Dec 2022 (figure 1).
USE svb_project;
GO

-- quartiles based on Dec 2022 uninsured share
CREATE OR ALTER VIEW v_event_panel AS
WITH baseline AS (
    SELECT
        CERT,
        DEP              AS dep_base,
        uninsured_share  AS x_base,
        NTILE(4) OVER (ORDER BY uninsured_share) AS x_quartile
    FROM v_bank_quarter
    WHERE event_time = 0
)
SELECT
    q.CERT, q.NAMEFULL, q.qdate, q.event_time,
    q.log_dep,
    100.0 * (q.DEP - b.dep_base) / b.dep_base AS dep_change_vs_dec22,
    b.x_base, b.x_quartile,
    q.log_assets, q.equity_ratio, q.loans_ratio, q.securities_ratio, q.roa
FROM v_bank_quarter q
JOIN baseline b ON b.CERT = q.CERT;
GO

-- medians, means get wrecked by mergers
CREATE OR ALTER VIEW v_event_quartiles AS
SELECT DISTINCT
    x_quartile,
    event_time,
    qdate,
    COUNT(*) OVER (PARTITION BY x_quartile, event_time) AS nb_banks,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY dep_change_vs_dec22)
        OVER (PARTITION BY x_quartile, event_time)       AS median_dep_change
FROM v_event_panel;
GO

SELECT * FROM v_event_quartiles ORDER BY x_quartile, event_time;
