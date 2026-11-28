# Regression results

## Table 1. Summary statistics

| Variable                                           |   Q1 2023 (SVB) mean |   Q1 2023 (SVB) sd |   Q1 2022 mean |   Q1 2022 sd |   All other quarters mean |   All other quarters sd |
|:---------------------------------------------------|---------------------:|-------------------:|---------------:|-------------:|--------------------------:|------------------------:|
| Total deposit growth, % (log x 100)                |                 0.46 |               5.52 |           3.05 |         5.36 |                      2.39 |                    5.79 |
| Uninsured deposit growth, %                        |                -4.39 |              20.28 |           4.73 |        18.17 |                      4.16 |                   17.63 |
| Insured deposit growth, %                          |                 2.67 |               7.63 |           2.72 |         5.51 |                      1.9  |                    5.49 |
| Lost > 5% of deposits (share)                      |                 0.11 |               0.32 |           0.04 |         0.2  |                      0.06 |                    0.23 |
| Uninsured share, Dec 2022, %                       |                27.41 |              14.56 |          27.39 |        14.51 |                     27.38 |                   14.51 |
| Log assets (previous quarter)                      |                12.86 |               1.52 |          12.83 |         1.51 |                     12.79 |                    1.51 |
| Equity / assets, %                                 |                10.2  |               7.63 |          11.54 |         6.75 |                     11.25 |                    7.17 |
| Loans / assets, %                                  |                60.82 |              17.71 |          56.43 |        16.51 |                     60.1  |                   16.92 |
| Securities / assets, %                             |                24.41 |              16.02 |          23.22 |        16.59 |                     21.67 |                   15.88 |
| Return on assets, %                                |                 1.21 |               8.49 |           1.29 |         7.41 |                      1.21 |                    6.45 |
| Unrealized loss / equity, Dec 2022, % (winsorized) |                38.87 |              53.16 |          38.96 |        53.29 |                     38.76 |                   52.63 |

Panel: 4,683 banks that reported in Dec 2022, 69,669 bank-quarters (Jun 2020 to Dec 2023). Growth rates winsorized at 1% and 99% within each quarter. Insured deposits = total minus uninsured, so the two parts add up to the total.


## Table 2. Two-period design: total deposit growth

|                              | (1) Crisis   | (2) Crisis   | (3) Crisis   | (4) Placebo   | (5) Placebo   | (6) Crisis vs placebo   |
|:-----------------------------|:-------------|:-------------|:-------------|:--------------|:--------------|:------------------------|
| Uninsured share (per 10 pts) | -0.197***    | -0.077       | -0.049       | -0.191***     | 0.038         | 0.038                   |
|                              | (0.074)      | (0.085)      | (0.089)      | (0.074)       | (0.086)       | (0.086)                 |
| Uninsured share x Crisis     |              |              |              |               |               | -0.115                  |
|                              |              |              |              |               |               | (0.102)                 |
| Crisis                       |              |              |              |               |               | -10.023***              |
|                              |              |              |              |               |               | (1.400)                 |
| Log assets                   |              | -0.120       | -0.103       |               | -0.391***     | -0.391***               |
|                              |              | (0.074)      | (0.079)      |               | (0.078)       | (0.078)                 |
| Equity ratio                 |              | 0.115***     | 0.116***     |               | 0.043**       | 0.043**                 |
|                              |              | (0.018)      | (0.018)      |               | (0.020)       | (0.020)                 |
| Loans ratio                  |              | 0.098***     | 0.099***     |               | 0.046***      | 0.046***                |
|                              |              | (0.013)      | (0.013)      |               | (0.010)       | (0.010)                 |
| Securities ratio             |              | 0.048***     | 0.046***     |               | 0.041***      | 0.041***                |
|                              |              | (0.013)      | (0.013)      |               | (0.009)       | (0.009)                 |
| ROA                          |              | -0.029**     | -0.029**     |               | -0.038**      | -0.038**                |
|                              |              | (0.013)      | (0.013)      |               | (0.016)       | (0.016)                 |
| Constant                     | 1.160***     | -5.905***    | -10.248***   | 3.717***      | 4.118***      | 4.118***                |
|                              | (0.197)      | (1.244)      | (1.824)      | (0.197)       | (1.078)       | (1.078)                 |
| Controls                     | No           | Yes          | Yes          | No            | Yes           | Yes (x crisis)          |
| State fixed effects          |              |              | Yes          |               |               |                         |
| SE clustered by bank         |              |              |              |               |               | Yes                     |
| Observations                 | 4,650        | 4,650        | 4,650        | 4,793         | 4,793         | 9,443                   |
| R-squared                    | 0.003        | 0.054        | 0.102        | 0.003         | 0.019         | 0.084                   |

Standard errors in parentheses. *** p<0.01, ** p<0.05, * p<0.10. Dependent variable: total deposit growth in % (Dec to Mar), winsorized at 1% and 99%. Crisis: Dec 2022 to Mar 2023. Placebo: Dec 2021 to Mar 2022. HC1 robust SEs in (1)-(5).


## Table 3. Main result: difference-in-differences with bank and quarter fixed effects

|                                 | Total (a)   | Total (b)   | Uninsured (a)   | Uninsured (b)   | Insured (a)   | Insured (b)   | Lost > 5% (a)   | Lost > 5% (b)   |
|:--------------------------------|:------------|:------------|:----------------|:----------------|:--------------|:--------------|:----------------|:----------------|
| Uninsured share x Crisis (b1)   | -0.401***   | -0.116      | -2.550***       | -1.878***       | 1.517***      | 1.667***      | 0.021***        | 0.017***        |
|                                 | (0.084)     | (0.088)     | (0.287)         | (0.311)         | (0.134)       | (0.140)       | (0.004)         | (0.004)         |
| Uninsured share x First quarter |             | -0.332***   |                 | -0.783***       |               | -0.175***     |                 | 0.004           |
|                                 |             | (0.059)     |                 | (0.179)         |               | (0.051)       |                 | (0.002)         |
| X x first quarter               | No          | Yes         | No              | Yes             | No            | Yes           | No              | Yes             |
| Bank and quarter fixed effects  | Yes         | Yes         | Yes             | Yes             | Yes           | Yes           | Yes             | Yes             |
| Observations                    | 69,669      | 69,669      | 69,506          | 69,506          | 69,661        | 69,661        | 69,669          | 69,669          |
| R-squared (within)              | 0.098       | 0.099       | 0.048           | 0.048           | 0.045         | 0.046         | 0.033           | 0.033           |

Standard errors in parentheses. *** p<0.01, ** p<0.05, * p<0.10. Dependent variables: quarterly growth (100 x log change) of total, uninsured and insured deposits, winsorized at 1%/99% per quarter, and a 0/1 dummy for losing more than 5% of deposits (linear probability model). X = uninsured share in Dec 2022, per 10 points. All columns: bank fixed effects, quarter fixed effects, controls from the previous quarter, and Dec 2022 controls x crisis. SEs clustered by bank.


## Table 4. Event study and pre-trend F-tests

| Outcome            | b(Mar 2023)   | SE      |   Largest pre-SVB |b| | F: all 10 pre-quarters = 0   | F: 7 pre-quarters 2021-22 = 0   |
|:-------------------|:--------------|:--------|----------------------:|:-----------------------------|:--------------------------------|
| Total deposits     | -0.642***     | (0.100) |                 0.6   | 20.55 (p=0.000)              | 11.93 (p=0.000)                 |
| Uninsured deposits | -3.820***     | (0.333) |                 2.467 | 10.78 (p=0.000)              | 13.36 (p=0.000)                 |
| Insured deposits   | 1.304***      | (0.138) |                 0.589 | 13.05 (p=0.000)              | 1.78 (p=0.086)                  |

Event study with bank and quarter fixed effects; X = uninsured share in Dec 2022 (per 10 pts) interacted with each quarter, Dec 2022 left out. Controls from the previous quarter. SEs clustered by bank. F = Wald statistic / q with the clustered covariance matrix; the 2021-22 test leaves out the COVID quarters of 2020. All coefficients: results/event_study_coefficients.csv.


## Table 5. Probability of a large outflow: LPM, probit, logit

| Sample                           | LPM       | LPM SE   | Probit AME   | Probit SE   | Logit AME   | Logit SE   |   Share with outflow |      N |
|:---------------------------------|:----------|:---------|:-------------|:------------|:------------|:-----------|---------------------:|-------:|
| Crisis                           | 0.0319*** | (0.0042) | 0.0269***    | (0.0032)    | 0.0265***   | (0.0032)   |                0.114 |  4,650 |
| Placebo                          | 0.0171*** | (0.0030) | 0.0121***    | (0.0019)    | 0.0115***   | (0.0018)   |                0.041 |  4,793 |
| Crisis minus placebo (LPM DiD)   | 0.0147*** | (0.0047) |              |             |             |            |                      |  9,443 |
| Panel DiD, 15 quarters (Table 3) | 0.0205*** | (0.0043) |              |             |             |            |                      | 69,669 |

Dependent variable = 1 if the bank lost more than 5% of its deposits in the quarter. Coefficients = change in probability for +10 pts of uninsured share (0.01 = 1 percentage point). AME = average marginal effect. All models include the controls. HC1 robust SEs; DiD rows clustered by bank. *** p<0.01, ** p<0.05, * p<0.10.


## Table 6. Who ran? Size and unrealized losses

|                                                     | Total: size   | Total: losses   | Uninsured: size   | Uninsured: losses   | Insured: size   | Insured: losses   |
|:----------------------------------------------------|:--------------|:----------------|:------------------|:--------------------|:----------------|:------------------|
| Uninsured share x Crisis (b1)                       | -0.382***     | -0.440***       | -1.977***         | -2.893***           | 1.152***        | 1.610***          |
|                                                     | (0.096)       | (0.097)         | (0.307)           | (0.329)             | (0.133)         | (0.157)           |
| X x Crisis x Large bank                             | -0.039        |                 | -1.767***         |                     | 1.227***        |                   |
|                                                     | (0.172)       |                 | (0.630)           |                     | (0.311)         |                   |
| Large bank x Crisis                                 | 0.902         |                 | 9.511***          |                     | -2.977***       |                   |
|                                                     | (0.594)       |                 | (2.607)           |                     | (1.002)         |                   |
| X x Crisis x Unrealized loss (per 50 pts of equity) |               | 0.057           |                   | 0.502**             |                 | -0.138            |
|                                                     |               | (0.067)         |                   | (0.234)             |                 | (0.084)           |
| Unrealized loss x Crisis                            |               | -0.196          |                   | -1.636*             |                 | 0.531**           |
|                                                     |               | (0.212)         |                   | (0.862)             |                 | (0.249)           |
| Observations                                        | 69,669        | 69,669          | 69,506            | 69,506              | 69,661          | 69,661            |
| R-squared (within)                                  | 0.098         | 0.098           | 0.048             | 0.048               | 0.047           | 0.046             |

Standard errors in parentheses. *** p<0.01, ** p<0.05, * p<0.10. Large bank = assets above $1 billion in Dec 2022 (979 banks). Unrealized loss = [(HTM cost - HTM fair value) + (AFS cost - AFS fair value)] / equity, Dec 2022, per 50 points. Bank and quarter fixed effects, controls, Dec 2022 controls x crisis. SEs clustered by bank.


## Table 7. Robustness checks

| Specification                                  | Total deposits    | Uninsured deposits   | Insured deposits   | Lost > 5% (0/1)   |
|:-----------------------------------------------|:------------------|:---------------------|:-------------------|:------------------|
| Baseline (Table 3, column a)                   | -0.401*** (0.084) | -2.550*** (0.287)    | 1.517*** (0.134)   | 0.021*** (0.004)  |
| + X x first quarter (seasonality)              | -0.116 (0.088)    | -1.878*** (0.311)    | 1.667*** (0.140)   | 0.017*** (0.004)  |
| + X x linear trend                             | -0.029 (0.083)    | -2.161*** (0.311)    | 1.545*** (0.140)   | 0.019*** (0.004)  |
| First quarters only (2021, 2022, 2023)         | -0.321*** (0.104) | -2.309*** (0.387)    | 1.519*** (0.168)   | 0.023*** (0.005)  |
| Drop likely mergers (assets +20% in a quarter) | -0.323*** (0.080) | -2.342*** (0.289)    | 1.511*** (0.132)   | 0.019*** (0.004)  |
| State x quarter fixed effects                  | -0.338*** (0.085) | -2.606*** (0.287)    | 1.606*** (0.133)   | 0.019*** (0.004)  |
| SEs clustered by state                         | -0.401*** (0.105) | -2.550*** (0.409)    | 1.517*** (0.169)   | 0.021*** (0.006)  |
| X from previous quarter (not Dec 2022)         | -0.230*** (0.085) | -0.860*** (0.281)    | 1.215*** (0.130)   | 0.013*** (0.004)  |
| Banks above $1 billion only                    | -0.446*** (0.157) | -3.841*** (0.590)    | 2.429*** (0.296)   | 0.014* (0.008)    |
| Not winsorized                                 | -0.610*** (0.190) | -3.886*** (0.563)    | 1.798*** (0.239)   | 0.021*** (0.004)  |

Each cell is b1 (uninsured share x crisis, per 10 pts) with its SE. All rows: bank fixed effects, quarter fixed effects (or state x quarter), controls. SEs clustered by bank unless stated. *** p<0.01, ** p<0.05, * p<0.10.
