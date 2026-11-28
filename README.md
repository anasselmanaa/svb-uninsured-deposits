# Did Uninsured Deposits Drive Bank Runs after SVB?

An econometrics project on the March 2023 collapse of Silicon Valley Bank, using quarterly data on **every FDIC-insured U.S. bank (4,683 banks)** from 2020 to 2023.

**Question:** did banks with a larger share of uninsured deposits (above the $250,000 FDIC limit) lose deposits after SVB failed, and did that money leave the bank or move into insured form?

**Answer in one line:** uninsured depositors did run in proportion to their bank's exposure, but mostly **into insured deposits at the same banks**: per +10 points of uninsured share, uninsured deposits grew **2.6 points less** and insured deposits **1.5 points more** in the SVB quarter (both p < 0.01), while total deposits barely moved.

![Uninsured vs insured deposits, Q1 2023 vs a normal first quarter](results/figures/fig4_uninsured_vs_insured.png)

---

## Key findings

Main model: difference-in-differences over 15 quarters with bank and quarter fixed effects (Stock & Watson Eq. 13.7 with T − 1 quarter dummies, Eq. 10.20), SEs clustered by bank.

| Outcome (quarterly growth) | Effect of +10 pts uninsured share in Q1 2023 | vs other first quarters only |
|---|---|---|
| Uninsured deposits | **−2.55\*\*\*** (0.29) | −1.88\*\*\* (0.31) |
| Insured deposits | **+1.52\*\*\*** (0.13) | +1.67\*\*\* (0.14) |
| Total deposits | −0.40\*\*\* (0.08) | −0.12 (0.09) |
| Probability of losing > 5% | +2.1 pts\*\*\* (0.4) | +1.7 pts\*\*\* (0.4) |

\*\*\* p < 0.01. Standard errors in parentheses.

1. **A weak design gives a false answer.** Comparing one crisis quarter with one placebo quarter (Eq. 13.6) finds no significant effect on total deposits. Looking only at total deposits hides the run.
2. **The run was a reshuffle.** Uninsured money fell and insured money rose at the same banks, consistent with depositors splitting accounts or using reciprocal deposit networks.
3. **It was short-lived and concentrated in larger banks.** The insured-deposit effect halves in Q2 2023 and is gone by Q3 2023; it is about twice as strong at banks above $1 billion.
4. **No sign of the "bad fundamentals" channel.** Banks with larger unrealized bond losses did not see a larger shift.
5. **Robust.** The uninsured and insured results stay significant at 1% in all 10 robustness checks (seasonality, trends, mergers, state × quarter fixed effects, state clustering, large banks only, no winsorizing, and more).

![Event study](results/figures/fig3_event_study.png)

Full write-up: [`report/report.md`](report/report.md). All tables: [`results/all_tables.md`](results/all_tables.md).

## Dashboard

A one-page Power BI dashboard that answers the main question for a non-technical audience: the three headline effects, uninsured deposit growth by group of banks, the event study, and where the money went in Q1 2023.

![Power BI dashboard](powerbi/dashboard.png)

Open [`powerbi/svb_dashboard.pbix`](powerbi/svb_dashboard.pbix) in Power BI Desktop, or see the [PDF version](powerbi/svb_dashboard.pdf). It reads the three files in `results/powerbi/`, which `regressions.py` writes.

---

## Methods

| Method | Reference (Stock & Watson, 4th ed.) | Table |
|---|---|---|
| Two-period DiD with controls, HC1 robust SEs | Eq. 13.6, Section 5.4 | 2 |
| DiD with 15 periods: bank + quarter fixed effects, clustered SEs | Eq. 13.7, Eq. 10.20, Section 10.5 | 3 |
| Event study and F-test of pre-trends | Section 10.4, Section 7.2 | 4 |
| Linear probability, probit and logit models | Chapter 11 | 5 |
| Interactions: binary × continuous, continuous × continuous | Eq. 8.32, Eq. 8.35 | 6 |
| Threats to internal validity and robustness | Chapter 9 | 7 |
| Log changes as percentage changes | Section 8.2 | all |

## Pipeline

```
data/raw/  FDIC quarterly CSVs (16 quarters)
   │  sql/00_docker_copy.sh     copy files into the SQL Server container
   ▼
SQL Server 2022 (Docker)
   │  sql/01_load.sql           create table with primary key, bulk load 78,503 rows
   │  sql/02_checks.sql         data-quality checks (duplicates, zeros, X > 100%, balanced panel)
   │  sql/03_clean.sql          views: variables, crisis/placebo samples, winsorizing
   │  sql/04_event_study.sql    views: bank-quarter panel and quartile medians
   │  sql/05_export.sql         export the two-period and quartile files
   │  sql/06_growth_panel.sql   quarterly growth of total, uninsured and insured deposits (main panel)
   ▼
data/  exported analysis files
   ▼
Python
   │  python/regressions.py     7 tables + 4 figures in results/ (about 1 minute)
   │  python/stata_version.do   the same models in Stata
   ▼
report/report.md               research proposal (question, motivation, design, results)
powerbi/svb_dashboard.pbix     one-page dashboard built on results/powerbi/
```

## Repository structure

```
sql/          SQL Server scripts, run in order 00 → 06
python/       regressions.py, requirements.txt, stata_version.do
data/raw/     FDIC call report extracts, one file per quarter (2020Q1-2023Q4)
data/         analysis files exported from SQL (used by Python and Stata)
results/      tables (.md, .csv) and figures (.png); results/powerbi/ feeds the dashboard
powerbi/      Power BI dashboard (.pbix, PDF and preview image)
report/       written report
```

## How to run

**Quick start (no SQL needed):** the analysis files are already in `data/`, so you can go straight to step 3.

1. The raw data is in `data/raw/` (one CSV per quarter). It comes from [FDIC BankFind Suite](https://banks.data.fdic.gov/bankfind-suite/financialreporting), fields: ASSET, CERT, DEP, DEPINS, DEPUNINS, EQ, LNLSNET, NAMEFULL, NETINC, REPDTE, ROA, SC, SCAA, SCAF, SCHA, SCHF, STALP. Amounts in $ thousands.
2. To rebuild from scratch: start SQL Server in Docker, run `sql/00_docker_copy.sh`, then `sql/01` to `sql/06`, saving the outputs as CSV in `data/` (`banks_before_after_svb.csv`, `deposits_by_group.csv`, `banks_growth_panel.csv`).
3. Run the regressions:

```bash
pip install -r python/requirements.txt
python python/regressions.py
```

## Tools

SQL Server 2022 (Docker) · Python (pandas, statsmodels, linearmodels, matplotlib) · Stata · Power BI

## References

- Diamond and Dybvig (1983), *Bank Runs, Deposit Insurance, and Liquidity*
- Jiang, Matvos, Piskorski and Seru (2024), *Monetary Tightening and U.S. Bank Fragility in 2023*
- Cipriani, Eisenbach and Kovner (2024), *Tracing Bank Runs in Real Time*
- Stock and Watson (2019), *Introduction to Econometrics*, 4th ed.
