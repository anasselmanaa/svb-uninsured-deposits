* same models as regressions.py, in Stata. run from project root
* needs: ssc install reghdfe / ftools
global controls log_assets equity_ratio loans_ratio securities_ratio roa

* two-period version (crisis vs placebo)
import delimited "data/banks_before_after_svb.csv", clear
gen x10      = uninsured_share / 10
gen crisis   = period == "crisis"
gen outflow5 = dep_growth < -5 if !missing(dep_growth)

* table 2
reg dep_growth_w x10 if crisis == 1, robust
reg dep_growth_w x10 $controls if crisis == 1, robust
encode stalp, gen(state)
reg dep_growth_w x10 $controls i.state if crisis == 1, robust
reg dep_growth_w x10 if crisis == 0, robust
reg dep_growth_w x10 $controls if crisis == 0, robust
reg dep_growth_w c.x10##i.crisis c.($controls)##i.crisis, vce(cluster cert)

* table 5: lost > 5%
foreach c in 1 0 {
    reg    outflow5 x10 $controls if crisis == `c', robust
    probit outflow5 x10 $controls if crisis == `c'
    margins, dydx(x10)
    logit  outflow5 x10 $controls if crisis == `c'
    margins, dydx(x10)
}
reg outflow5 c.x10##i.crisis c.($controls)##i.crisis, vce(cluster cert)

* quarterly panel
import delimited "data/banks_growth_panel.csv", clear
gen q = qofd(date(qdate, "YMD"))
format q %tq
xtset cert q

* winsorize p1/p99 by quarter
foreach v in dep_growth unins_growth ins_growth {
    bysort q: egen p1  = pctile(`v'), p(1)
    bysort q: egen p99 = pctile(`v'), p(99)
    gen `v'_w = min(max(`v', p1), p99) if !missing(`v')
    drop p1 p99
}
gen outflow5 = dep_growth < 100 * ln(0.95)
gen xb     = x_dec22 / 10
gen crisis = q == tq(2023q1)
gen xc     = xb * crisis
gen xq1    = xb * (quarter_of_year == 1)
foreach c in log_assets equity_ratio loans_ratio securities_ratio roa {
    gen `c'   = `c'_lag
    gen `c'_c = `c'_dec22 * crisis
}
global cc log_assets_c equity_ratio_c loans_ratio_c securities_ratio_c roa_c

* table 3: main DiD
foreach y in dep_growth_w unins_growth_w ins_growth_w outflow5 {
    reghdfe `y' xc $controls $cc,     absorb(cert q) vce(cluster cert)
    reghdfe `y' xc xq1 $controls $cc, absorb(cert q) vce(cluster cert)
}

* table 4: event study, 2022q4 = base
foreach y in dep_growth_w unins_growth_w ins_growth_w {
    reghdfe `y' ib(`=tq(2022q4)').q#c.xb $controls, absorb(cert q) vce(cluster cert)
    testparm i(`=tq(2021q1)'/`=tq(2022q3)').q#c.xb
}

* table 6: size / unrealized losses
gen lc     = large_dec22 * crisis
gen xlc    = xb * lc
bysort cert (q): gen first = _n == 1
_pctile loss_dec22 if first, p(1 99)            // one obs per bank
gen loss50 = min(max(loss_dec22, r(r1)), r(r2)) / 50
gen lossc  = loss50 * crisis
gen xlossc = xb * lossc
foreach y in dep_growth_w unins_growth_w ins_growth_w {
    reghdfe `y' xc xlc lc $controls $cc,         absorb(cert q) vce(cluster cert)
    reghdfe `y' xc xlossc lossc $controls $cc,   absorb(cert q) vce(cluster cert)
}

* one of the robustness checks (state x quarter FE)
egen stq = group(stalp q)
reghdfe unins_growth_w xc $controls $cc, absorb(cert stq) vce(cluster cert)
