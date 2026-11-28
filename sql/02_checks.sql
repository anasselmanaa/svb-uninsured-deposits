-- Sanity checks on banks_raw. Each line = number of rows breaking that rule.
USE svb_project;
GO

SELECT 'Duplicate bank x quarter'        AS check_name, COUNT(*) AS n_rows
FROM (SELECT CERT, REPDTE FROM banks_raw GROUP BY CERT, REPDTE HAVING COUNT(*) > 1) d
UNION ALL
SELECT 'Deposits missing or = 0',          COUNT(*) FROM banks_raw WHERE DEP IS NULL OR DEP <= 0
UNION ALL
SELECT 'Assets missing or = 0',            COUNT(*) FROM banks_raw WHERE ASSET IS NULL OR ASSET <= 0
UNION ALL
SELECT 'Equity missing or <= 0',           COUNT(*) FROM banks_raw WHERE EQ IS NULL OR EQ <= 0
UNION ALL
SELECT 'Uninsured deposits missing',       COUNT(*) FROM banks_raw WHERE DEPUNINS IS NULL
UNION ALL
SELECT 'Uninsured > total deposits (X > 100%)', COUNT(*) FROM banks_raw WHERE DEPUNINS > DEP;
-- got 0, 821, 0, 412, 0, 6. Zero DEP/EQ rows get dropped in 03, X > 100% is capped there too
GO

-- the 6 weird ones
SELECT NAMEFULL, REPDTE, DEP, DEPUNINS, 100.0 * DEPUNINS / DEP AS x_pct
FROM banks_raw
WHERE DEPUNINS > DEP;
GO

SELECT COUNT(*) AS banks_in_all_16_quarters
FROM (SELECT CERT FROM banks_raw GROUP BY CERT HAVING COUNT(*) = 16) b;
-- 4613 banks report every quarter
