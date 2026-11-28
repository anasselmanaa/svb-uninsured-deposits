# Uninsured Deposits and Bank Runs after the Collapse of Silicon Valley Bank

*Empirical Research Proposal, Introduction to Econometrics (Prof. Qiang Wen), Fall 2026*

---

## 1. Research Question

On 10 March 2023, Silicon Valley Bank (SVB) failed after its depositors withdrew $42 billion in a single day. SVB was unusual in one respect: 87% of its deposits were above the $250,000 limit of the Federal Deposit Insurance Corporation (FDIC) and therefore uninsured. Uninsured depositors have the strongest reason to run, because they may lose money if their bank fails.

This study asks:

> **Did U.S. banks with a larger share of uninsured deposits lose more uninsured deposits after the failure of SVB, and did that money leave the bank or move into insured form?**

- **Main explanatory variable (X):** the uninsured deposit share in December 2022, before the shock: uninsured deposits divided by total deposits (%).
- **Outcomes (Y):** quarterly growth of (1) uninsured deposits, (2) insured deposits, (3) total deposits, and (4) a dummy for losing more than 5% of deposits in the quarter (a "large outflow").
- **Population:** all FDIC-insured commercial banks and savings institutions in the United States (4,683 banks reporting in December 2022).

**Extension.** Is the effect stronger for larger banks and for banks that, like SVB, carried large unrealized losses on their bond portfolios?

Because the uninsured share is chosen by banks and not randomly assigned, the design compares the same banks across 15 quarters, so that each bank serves as its own control (bank fixed effects), and tests whether the SVB quarter differs from normal quarters.

---

## 2. Research Motivation

### 2.1 Background

Between March 2022 and July 2023 the Federal Reserve raised its policy rate from near zero to above 5%. Bonds bought at low interest rates lost market value, and U.S. banks held about $620 billion of unrealized losses at the end of 2022 (FDIC). SVB had invested most of its deposits in long-term bonds. When it announced a $1.8 billion loss on 8 March 2023, its mostly uninsured depositors ran.

The regulators then acted quickly. On 12 March they guaranteed all deposits at SVB and Signature Bank, and the Federal Reserve opened the Bank Term Funding Program, which lent to banks against their bonds at face value. Whether these actions stopped the panic from spreading to other banks with many uninsured depositors is an open empirical question with direct policy relevance: the FDIC's 2023 report on deposit insurance reform discussed raising coverage for business accounts.

### 2.2 Competing mechanisms

1. **Panic (run) mechanism.** In the Diamond and Dybvig (1983) model, depositors who fear that others will withdraw first have an incentive to withdraw too. Only uninsured depositors face a loss, so this channel predicts that **uninsured deposits fall more** at banks with more uninsured deposits, and that **total deposits fall** as well.
2. **Reshuffling (insurance-seeking) mechanism.** Uninsured depositors do not need to leave the bank to become safe. They can split balances across accounts or banks, or use reciprocal deposit networks that turn a large deposit into several insured ones. This channel predicts that **uninsured deposits fall but insured deposits rise** at the same banks, so total deposits change little.
3. **Fundamentals mechanism.** Depositors run only when the bank is actually weak (Goldstein and Pauzner, 2005; Jiang, Matvos, Piskorski and Seru, 2024). This predicts a stronger effect where unrealized losses are large: a **negative X × loss interaction**.
4. **Guarantee (calming) mechanism.** If depositors believed that the 12 March guarantee would be extended to any bank in trouble, uninsured depositors had little reason to move. This predicts **no effect**, or an effect that disappears quickly after March 2023.
5. **Flight to large banks.** Depositors may have moved money from regional banks to the largest "too big to fail" banks (Cipriani, Eisenbach and Kovner, 2024). This predicts that the effect differs by bank size.

The panic and reshuffling mechanisms agree on uninsured deposits but give opposite predictions for insured deposits, so splitting deposits into their two parts is what separates them.

---

## 3. Research Design

### 3.1 Data and sample

- **Source:** FDIC BankFind Suite, quarterly Call Report data for every insured institution.
- **Period:** 16 quarters, March 2020 to December 2023 (78,503 bank-quarter rows), giving 15 quarterly growth rates (June 2020 to December 2023).
- **Unit of observation:** the bank (FDIC certificate number, CERT) in a quarter.
- **Panel sample:** the 4,683 banks that reported in December 2022, followed over all quarters in which they report (69,669 bank-quarters).
- **Two-period samples (Section 3.3, Model 1):** banks reporting in December 2022 followed to March 2023 (crisis), and banks reporting in December 2021 followed to March 2022 (placebo).
- **Restrictions:** deposits, assets and equity must be positive; a growth rate is computed only when the previous quarter is the quarter just before.
- **Processing:** loaded and cleaned in SQL Server (primary key on CERT and report date, data-quality checks, views for each sample) and analysed in Python (statsmodels, linearmodels); the same models are written in Stata.

### 3.2 Variables

| Variable | Definition | Timing |
|---|---|---|
| **Y1**: uninsured deposit growth | 100 × [ln(DEPUNINS_t) − ln(DEPUNINS_t−1)] | Each quarter |
| **Y2**: insured deposit growth | Same for insured = DEP − DEPUNINS | Each quarter |
| **Y3**: total deposit growth | Same for DEP | Each quarter |
| **Y4**: large outflow | 1 if total deposits fell by more than 5% | Each quarter |
| **X**: uninsured share | DEPUNINS / DEP × 100 | Dec 2022 (fixed) |
| Crisis | 1 in Q1 2023 (the SVB quarter), 0 otherwise | |
| Log assets | ln(ASSET), bank size | Previous quarter |
| Equity ratio | EQ / ASSET × 100 | Previous quarter |
| Loans ratio | LNLSNET / ASSET × 100 | Previous quarter |
| Securities ratio | SC / ASSET × 100 | Previous quarter |
| ROA | Net income / assets (%) | Previous quarter |
| Unrealized loss | [(SCHA − SCHF) + (SCAA − SCAF)] / EQ × 100 | Dec 2022 |
| Large bank | 1 if assets above $1 billion | Dec 2022 |

**Log changes.** A change in ln(Y) times 100 is approximately the percentage change in Y (S&W Section 8.2). Because insured = total − uninsured, the two parts add up to total deposits.

**Why these controls.** Each control is a likely cause of both X and Y (omitted variable bias, S&W Eq. 6.1). Large banks attract big corporate clients, so they have more uninsured deposits, and their deposits may move differently for reasons unrelated to panic. Capital, business model and profitability affect both the type of depositor a bank attracts and how safe depositors feel. Controls are measured in the previous quarter, so they cannot be affected by the current quarter's deposit flows; their December 2022 values are also interacted with the crisis dummy, so that their effect may change in the crisis.

**Outliers.** Growth rates have extreme values caused by mergers. Each growth rate is winsorized at the 1st and 99th percentile within each quarter; results without winsorizing and without likely mergers are reported as checks.

### 3.3 Empirical models

All coefficients on X are reported per +10 percentage points of uninsured share.

**Model 1: two-period design (S&W Eq. 13.6).** For the crisis quarter and, separately, a placebo quarter one year earlier:

$$\Delta Y_i = \beta_0 + \beta_1 X_i + \beta_2 W_{1i} + \dots + \beta_{1+r} W_{ri} + u_i$$

with heteroskedasticity-robust (HC1) standard errors (S&W Section 5.4), and the crisis-minus-placebo difference from the pooled regression with X × Crisis, clustered by bank.

**Model 2 (main): differences-in-differences with 15 quarters.** S&W Eq. 13.7 extended to many periods "to contain T − 1 binary variables indicating the different time periods" (S&W p. 494, Section 10.4), with bank fixed effects (S&W Eq. 10.20):

$$Y_{it} = \alpha_i + \lambda_t + \beta_1 (X_i \times \text{Crisis}_t) + \gamma' W_{i,t-1} + \delta' (W_i^{Dec22} \times \text{Crisis}_t) + u_{it}$$

- α_i, the bank fixed effect, removes each bank's normal growth rate. This matters because high-uninsured banks grew faster during COVID: a bank that always grows fast is compared with itself.
- λ_t, the quarter fixed effect, removes shocks common to all banks in a quarter (interest-rate changes, the general Q1 2023 outflow).
- **β₁ is the DiD estimate:** how much more (or less) a bank's deposits grew in the SVB quarter, compared with its own normal quarters, for each +10 points of uninsured share.
- Column (b) adds X × First-quarter dummy, because business deposits are seasonal (they leave in the first quarter for taxes and bonuses). β₁ then compares Q1 2023 with the other first quarters only.
- Standard errors are clustered by bank (S&W Section 10.5), because the errors of one bank are correlated over time.

**Model 3: event study (Section 10.4).**

$$Y_{it} = \alpha_i + \lambda_t + \sum_{k \neq \text{Dec 2022}} \beta_k (X_i \times 1[t = k]) + \gamma' W_{i,t-1} + u_{it}$$

β_k shows the effect of X in each quarter relative to December 2022. A pre-trend test is the F-statistic for H₀: all β_k before December 2022 = 0 (joint hypothesis, S&W Section 7.2), computed with the clustered covariance matrix (F = Wald / q).

**Model 4: binary outcome (S&W Chapter 11).** Large outflow as Y in a linear probability model (Key Concept 11.1), a probit and a logit, reporting average marginal effects.

**Model 5: interactions (S&W Section 8.3).** Model 2 with
- X × Crisis × Large bank (binary × continuous, as in Eq. 8.32), and
- X × Crisis × Unrealized loss (continuous × continuous, as in Eq. 8.35, where the effect of X is β₁ + β₂ × Loss, Eq. 8.36).

Lower-order terms that do not change over time (X × Large, X × Loss) are absorbed by the bank fixed effects; Large × Crisis and Loss × Crisis are included.

### 3.4 Identification

β₁ in Model 2 is causal if, without SVB, the growth of high- and low-uninsured banks in Q1 2023 would have differed in the same way as it did in their normal quarters (conditional parallel trends). The design addresses the main threats to internal validity (S&W Chapter 9):

| Threat | How it is handled |
|---|---|
| High-uninsured banks have different growth paths (COVID inflows) | Bank fixed effects; X × linear trend (Table 7) |
| First-quarter seasonality of business deposits | X × First quarter; sample of first quarters only (Tables 3, 7) |
| Regional shocks (e.g. California, tech regions) | State × quarter fixed effects (Table 7) |
| Mergers create jumps in deposits | Winsorizing; dropping quarters with asset growth above 20% (Table 7) |
| Omitted bank characteristics | Controls, and their interaction with the crisis |
| Correlated errors within bank or state | SEs clustered by bank; by state (Table 7) |
| Survivorship: SVB and Signature failed before reporting Q1 2023 | Excluded by construction, so estimates are conservative (the largest runs are missing) |
| Measurement: uninsured deposits are banks' own estimates | Results hold for total deposits and for the 0/1 outcome, which do not use the split |

**Remaining limits.** The event study rejects equal pre-trends for total and uninsured deposits, so β₁ for those outcomes relies on the SVB quarter being far outside the range of normal quarters (which it is, Figure 3) rather than on perfectly parallel trends. For insured deposits the pre-trend test does not reject at 5% for 2021–2022.

### 3.5 Mechanisms

- **Panic vs reshuffling:** the sign of β₁ for insured deposits (Y2).
- **Fundamentals:** the X × Crisis × Loss interaction.
- **Flight to large banks:** the X × Crisis × Large interaction.
- **Calming effect of the guarantee:** the event-study path after March 2023. If the guarantee calmed depositors, the effect should fade within one or two quarters.

---

## 4. Expected Results and Preliminary Evidence

**Predictions.** The panic mechanism predicts β₁ < 0 for uninsured and total deposits. The reshuffling mechanism predicts β₁ < 0 for uninsured deposits and β₁ > 0 for insured deposits, with total deposits nearly unchanged. The guarantee mechanism predicts β₁ ≈ 0.

**Preliminary results** (full tables in `results/all_tables.md`; per +10 points of uninsured share):

1. **The simple two-period regression is misleading** (Table 2). Without controls, β₁ = −0.20 (p < 0.01) in the crisis, but the same value appears in the placebo year (−0.19). With controls, the crisis-minus-placebo difference is −0.12 (SE 0.10), not significant. Comparing one quarter with one other quarter is too weak a design.
2. **Uninsured deposits left high-uninsured banks** (Table 3). In the SVB quarter, uninsured deposits grew **2.55 percentage points less** (SE 0.29) than in the bank's normal quarters; 1.88 points less (SE 0.31) compared with other first quarters. Moving from the 10th to the 90th percentile of uninsured share (11% to 47%) means about **9 points** more uninsured outflow.
3. **Insured deposits rose at the same banks** (Table 3): **+1.52 points** (SE 0.13), +1.67 compared with other first quarters. This is the reshuffling mechanism: much of the "run" was uninsured money becoming insured, not money leaving the banking system.
4. **Total deposits:** −0.40 (SE 0.08), but −0.12 (not significant) once first-quarter seasonality is controlled. The net outflow is small and not robust; the composition shift is large and robust.
5. **Large outflows** (Tables 3 and 5): the probability of losing more than 5% of deposits rose by **2.1 points** (SE 0.4) in the SVB quarter. Probit and logit give the same picture (average marginal effects 2.7 points in the crisis vs 1.2 in the placebo).
6. **Event study** (Table 4, Figure 3): Q1 2023 is far outside the range of all ten earlier quarters for uninsured deposits (−3.82 vs at most −2.47 before) and insured deposits (+1.30 vs at most 0.59 before). The effect on insured deposits fades to +0.72 in Q2 2023 and to zero by Q3 2023, consistent with the calming effect of the guarantee.
7. **Who ran?** (Table 6): the shift was much stronger at banks above $1 billion (uninsured −1.77 and insured +1.23 extra points per +10 of X). There is **no support for the fundamentals channel**: banks with larger unrealized losses did not see a larger shift (the interaction for uninsured deposits is +0.50, the opposite sign).
8. **Robustness** (Table 7): the uninsured and insured results keep their sign and significance at 1% in all ten specifications (seasonality, trend, first quarters only, no mergers, state × quarter fixed effects, state clustering, lagged X, large banks only, no winsorizing).

**Interpretation.** After SVB, depositors above the insurance limit did react, and they reacted in proportion to how exposed their bank was. But most of them protected themselves by moving money into insured form rather than by leaving their bank, so total deposits barely moved for the typical bank. A run on uninsured deposits that does not show up in total deposits is invisible to anyone who looks only at total deposits, which is what the two-period regression in Table 2 does.

**If results differ from expectations.** The design cannot tell which tool depositors used (splitting accounts, reciprocal deposit networks, or moving money to other banks below the limit). Call Report data on reciprocal deposits would separate these, which is the natural next step, as would weekly data that capture the run before it partly reversed.

---

## References

- Choi, D. B., Goldsmith-Pinkham, P. and Yorulmazer, T. (2023). Contagion Effects of the Silicon Valley Bank Run. NBER Working Paper 31772.
- Cipriani, M., Eisenbach, T. M. and Kovner, A. (2024). Tracing Bank Runs in Real Time. Federal Reserve Bank of New York Staff Report 1104.
- Diamond, D. W. and Dybvig, P. H. (1983). Bank Runs, Deposit Insurance, and Liquidity. *Journal of Political Economy*, 91(3), 401–419.
- Goldstein, I. and Pauzner, A. (2005). Demand-Deposit Contracts and the Probability of Bank Runs. *Journal of Finance*, 60(3), 1293–1327.
- Jiang, E. X., Matvos, G., Piskorski, T. and Seru, A. (2024). Monetary Tightening and U.S. Bank Fragility in 2023: Mark-to-Market Losses and Uninsured Depositor Runs? *Journal of Financial Economics*, 159.
- Stock, J. H. and Watson, M. W. (2019). *Introduction to Econometrics*, 4th ed. Pearson.
- FDIC (2023). Options for Deposit Insurance Reform.
