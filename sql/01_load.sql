-- Load the 16 quarterly FDIC call report extracts (2020Q1-2023Q4) into banks_raw.
-- Amounts are in $ thousands. Run 00_docker_copy.sh first.

IF DB_ID('svb_project') IS NULL
    CREATE DATABASE svb_project;
GO
USE svb_project;
GO

DROP TABLE IF EXISTS banks_raw;
GO

CREATE TABLE banks_raw (
    -- columns in the same order as the FDIC export
    ASSET     BIGINT,
    CERT      INT NOT NULL,
    DEP       BIGINT,
    DEPINS    BIGINT,
    DEPUNINS  BIGINT,        -- uninsured (> $250k)
    EQ        BIGINT,
    ID        VARCHAR(30),
    LNLSNET   BIGINT,
    NAMEFULL  NVARCHAR(200),
    NETINC    BIGINT,
    REPDTE    VARCHAR(8) NOT NULL,   -- yyyymmdd
    ROA       FLOAT,
    SC        BIGINT,
    SCAA      BIGINT,        -- AFS amortized cost
    SCAF      BIGINT,        -- AFS fair value
    SCHA      BIGINT,        -- HTM amortized cost
    SCHF      BIGINT,        -- HTM fair value
    STALP     VARCHAR(2),
    CONSTRAINT pk_banks_raw PRIMARY KEY (CERT, REPDTE)
);
GO

BULK INSERT banks_raw FROM '/tmp/q2020_1.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2020_2.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2020_3.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2020_4.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2021_1.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2021_2.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2021_3.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2021_4.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2022_1.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2022_2.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2022_3.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2022_4.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2023_1.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2023_2.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2023_3.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
BULK INSERT banks_raw FROM '/tmp/q2023_4.csv' WITH (FORMAT='CSV', FIRSTROW=2, FIELDQUOTE='"', ROWTERMINATOR='0x0a');
GO

-- should be 78,503 rows, ~5,180 banks in 2020 down to ~4,660 at end of 2023
SELECT REPDTE, COUNT(*) AS nb_banks
FROM banks_raw
GROUP BY REPDTE
ORDER BY REPDTE;
