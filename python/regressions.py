# SVB (March 2023): did banks with more uninsured deposits lose deposits, and
# did the money leave or just move into insured accounts?
# Reads the CSVs exported from SQL (data/) and writes tables/figures to results/.
from pathlib import Path
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from linearmodels.panel import PanelOLS
from scipy import stats

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "results"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

CONTROL_VARS = ["log_assets", "equity_ratio", "loans_ratio", "securities_ratio", "roa"]
CONTROLS = " + ".join(CONTROL_VARS)
CONTROLS_X_CRISIS = " + ".join(f"{c}_crisis" for c in CONTROL_VARS)

SVB_QUARTER = pd.Period("2023Q1")
BASE_QUARTER = pd.Period("2022Q4")

OUTCOMES = {
    "dep_growth_w": "Total deposits",
    "unins_growth_w": "Uninsured deposits",
    "ins_growth_w": "Insured deposits",
    "outflow5": "Lost > 5% (0/1)",
}

LABELS = {
    "x10": "Uninsured share (per 10 pts)",
    "x10:crisis": "Uninsured share x Crisis",
    "crisis": "Crisis",
    "log_assets": "Log assets",
    "equity_ratio": "Equity ratio",
    "loans_ratio": "Loans ratio",
    "securities_ratio": "Securities ratio",
    "roa": "ROA",
    "Intercept": "Constant",
    "x_crisis": "Uninsured share x Crisis (b1)",
    "x_q1": "Uninsured share x First quarter",
    "x_trend": "Uninsured share x Trend",
    "xlag_crisis": "Lagged uninsured share x Crisis",
    "xlag": "Lagged uninsured share",
    "x_large_crisis": "X x Crisis x Large bank",
    "large_crisis": "Large bank x Crisis",
    "x_loss_crisis": "X x Crisis x Unrealized loss (per 50 pts of equity)",
    "loss_crisis": "Unrealized loss x Crisis",
}

STARS_NOTE = "*** p<0.01, ** p<0.05, * p<0.10."


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def std_errors(model):
    return model.bse if hasattr(model, "bse") else model.std_errors


def regression_table(models, keep, notes="", r2_label="R-squared"):
    # models = {column: (fit, {extra row: value})}
    rows = []
    for var in keep:
        coef_row, se_row = {"": LABELS.get(var, var)}, {"": ""}
        for name, (m, _) in models.items():
            if var in m.params.index:
                coef_row[name] = f"{m.params[var]:.3f}{stars(m.pvalues[var])}"
                se_row[name] = f"({std_errors(m)[var]:.3f})"
            else:
                coef_row[name] = se_row[name] = ""
        rows += [coef_row, se_row]

    extra_labels = []
    for _, extra in models.values():
        extra_labels += [k for k in extra if k not in extra_labels]
    for label in extra_labels:
        rows.append({"": label, **{n: extra.get(label, "") for n, (_, extra) in models.items()}})

    rows.append({"": "Observations", **{n: f"{int(m.nobs):,}" for n, (m, _) in models.items()}})
    rows.append({"": r2_label, **{n: f"{m.rsquared:.3f}" for n, (m, _) in models.items()}})

    df = pd.DataFrame(rows).fillna("")
    note = f"Standard errors in parentheses. {STARS_NOTE} {notes}".strip()
    return df, note


def save_table(name, title, df, note):
    df.to_csv(OUT / f"{name}.csv", index=False)
    text = f"## {title}\n\n{df.to_markdown(index=False)}\n\n{note}\n"
    (OUT / f"{name}.md").write_text(text)
    print(text)
    return text


def winsorize(s, by):
    # mergers show up as +300% "growth" in a quarter, so clip at p1/p99
    lo = s.groupby(by).transform(lambda x: x.quantile(0.01))
    hi = s.groupby(by).transform(lambda x: x.quantile(0.99))
    return s.clip(lo, hi)


def panel_fe(formula, data, cluster="bank", absorb=None):
    # bank + quarter FE, clustered by bank. absorb= swaps quarter FE for another
    # grouping (state x quarter in the robustness table)
    if absorb is not None:
        return _two_way_demeaned(formula, data, absorb)
    model = PanelOLS.from_formula(f"{formula} + EntityEffects + TimeEffects", data, drop_absorbed=True)
    if cluster == "state":
        return model.fit(cov_type="clustered", clusters=data[["state_id"]])
    return model.fit(cov_type="clustered", cluster_entity=True)


def _two_way_demeaned(formula, data, absorb, tol=1e-8, max_iter=500):
    # PanelOLS takes forever with ~700 state-quarter dummies. Demeaning by bank
    # and by group in turn until it converges gives the same coefficients.
    y, rhs = [part.strip() for part in formula.split("~")]
    cols = [y] + [v.strip() for v in rhs.split("+")]
    d = data[cols].astype(float).copy()
    bank = data.index.get_level_values(0).values
    group = data[absorb].values
    for _ in range(max_iter):
        previous = d.values.copy()
        d = d - d.groupby(bank).transform("mean").values
        d = d - d.groupby(group).transform("mean").values
        if np.abs(d.values - previous).max() < tol:
            break
    res = smf.ols(f"{y} ~ {rhs} - 1", d.reset_index(drop=True)).fit(
        cov_type="cluster", cov_kwds={"groups": bank})
    res.std_errors = res.bse
    return res


def joint_f_test(model, names):
    # H0: all coefs in names = 0.  F = Wald / q
    wald = model.wald_test(formula=", ".join(f"{n} = 0" for n in names))
    q = len(names)
    return wald.stat / q, q, 1 - stats.chi2.cdf(wald.stat, q)


def load_two_period():
    cs = pd.read_csv(DATA / "banks_before_after_svb.csv")
    cs["x10"] = cs["uninsured_share"] / 10   # per 10 pts
    cs["crisis"] = (cs["period"] == "crisis").astype(int)
    cs["outflow5"] = np.where(cs["dep_growth"].notna(), (cs["dep_growth"] < -5).astype(float), np.nan)
    return cs


def load_panel():
    pn = pd.read_csv(DATA / "banks_growth_panel.csv", parse_dates=["qdate"])
    pn["q"] = pn["qdate"].dt.to_period("Q")

    for v in ["dep_growth", "unins_growth", "ins_growth"]:
        pn[f"{v}_w"] = winsorize(pn[v], pn["q"])
    pn["outflow5"] = (pn["dep_growth"] < 100 * np.log(0.95)).astype(float)

    # X is frozen at Dec 2022 so it can't react to the run itself
    pn["x"] = pn["x_dec22"] / 10
    pn["crisis"] = (pn["q"] == SVB_QUARTER).astype(int)
    pn["x_crisis"] = pn["x"] * pn["crisis"]

    pn["x_q1"] = pn["x"] * (pn["quarter_of_year"] == 1)     # deposits dip every Q1 anyway
    pn["x_trend"] = pn["x"] * pn["event_time"]
    pn["xlag"] = pn["x_lag"] / 10
    pn["xlag_crisis"] = pn["xlag"] * pn["crisis"]
    pn["merger"] = (pn["asset_growth"] > 20).astype(int)     # rough flag for acquisitions

    pn["large_crisis"] = pn["large_dec22"] * pn["crisis"]
    pn["x_large_crisis"] = pn["x"] * pn["large_crisis"]
    lo, hi = pn.drop_duplicates("CERT")["loss_dec22"].quantile([0.01, 0.99])
    pn["loss_w"] = pn["loss_dec22"].clip(lo, hi)
    pn["loss_crisis"] = pn["loss_w"] / 50 * pn["crisis"]
    pn["x_loss_crisis"] = pn["x"] * pn["loss_crisis"]

    pn["state_id"] = pn["STALP"].astype("category").cat.codes
    pn["state_q"] = (pn["STALP"] + "_" + pn["q"].astype(str)).astype("category").cat.codes

    # lagged controls + Dec 2022 controls x crisis
    for c in CONTROL_VARS:
        pn[c] = pn[f"{c}_lag"]
        pn[f"{c}_crisis"] = pn[f"{c}_dec22"] * pn["crisis"]

    return pn


def table_summary(pn):
    samples = {
        "Q1 2023 (SVB)": pn[pn["q"] == SVB_QUARTER],
        "Q1 2022": pn[pn["q"] == pd.Period("2022Q1")],
        "All other quarters": pn[pn["q"] != SVB_QUARTER],
    }
    variables = {
        "dep_growth_w": "Total deposit growth, % (log x 100)",
        "unins_growth_w": "Uninsured deposit growth, %",
        "ins_growth_w": "Insured deposit growth, %",
        "outflow5": "Lost > 5% of deposits (share)",
        "x_dec22": "Uninsured share, Dec 2022, %",
        "log_assets": "Log assets (previous quarter)",
        "equity_ratio": "Equity / assets, %",
        "loans_ratio": "Loans / assets, %",
        "securities_ratio": "Securities / assets, %",
        "roa": "Return on assets, %",
        "loss_w": "Unrealized loss / equity, Dec 2022, % (winsorized)",
    }
    rows = []
    for var, label in variables.items():
        row = {"Variable": label}
        for name, g in samples.items():
            row[f"{name} mean"] = round(g[var].mean(), 2)
            row[f"{name} sd"] = round(g[var].std(), 2)
        rows.append(row)
    note = (f"Panel: {pn['CERT'].nunique():,} banks that reported in Dec 2022, {len(pn):,} bank-quarters "
            "(Jun 2020 to Dec 2023). Growth rates winsorized at 1% and 99% within each quarter. "
            "Insured deposits = total minus uninsured, so the two parts add up to the total.")
    return save_table("table1_summary", "Table 1. Summary statistics", pd.DataFrame(rows), note)


def table_two_period(cs):
    crisis, placebo = cs[cs["crisis"] == 1], cs[cs["crisis"] == 0]
    pooled = cs[cs["dep_growth_w"].notna()]
    simple, full = "dep_growth_w ~ x10", f"dep_growth_w ~ x10 + {CONTROLS}"

    models = {
        "(1) Crisis": (smf.ols(simple, crisis).fit(cov_type="HC1"), {"Controls": "No"}),
        "(2) Crisis": (smf.ols(full, crisis).fit(cov_type="HC1"), {"Controls": "Yes"}),
        "(3) Crisis": (smf.ols(f"{full} + C(STALP)", crisis).fit(cov_type="HC1"),
                       {"Controls": "Yes", "State fixed effects": "Yes"}),
        "(4) Placebo": (smf.ols(simple, placebo).fit(cov_type="HC1"), {"Controls": "No"}),
        "(5) Placebo": (smf.ols(full, placebo).fit(cov_type="HC1"), {"Controls": "Yes"}),
        "(6) Crisis vs placebo": (
            smf.ols(f"dep_growth_w ~ x10 * crisis + ({CONTROLS}) * crisis", pooled)
               .fit(cov_type="cluster", cov_kwds={"groups": pooled["CERT"]}),
            {"Controls": "Yes (x crisis)", "SE clustered by bank": "Yes"}),
    }
    df, note = regression_table(
        models, ["x10", "x10:crisis", "crisis"] + CONTROL_VARS + ["Intercept"],
        "Dependent variable: total deposit growth in % (Dec to Mar), winsorized at 1% and 99%. "
        "Crisis: Dec 2022 to Mar 2023. Placebo: Dec 2021 to Mar 2022. HC1 robust SEs in (1)-(5).")
    return save_table("table2_two_period", "Table 2. Two-period design: total deposit growth", df, note)


def table_main(panel):
    # y_it = a_i + l_t + b1 * X_i * Crisis_t + controls
    # (b) adds X x Q1 so 2023Q1 is only compared with other first quarters
    fits, models = {}, {}
    for y, label in OUTCOMES.items():
        s = panel.dropna(subset=[y])
        base = panel_fe(f"{y} ~ x_crisis + {CONTROLS} + {CONTROLS_X_CRISIS}", s)
        seasonal = panel_fe(f"{y} ~ x_crisis + x_q1 + {CONTROLS} + {CONTROLS_X_CRISIS}", s)
        fits[y] = base
        short = label.replace(" deposits", "").replace(" (0/1)", "")
        models[f"{short} (a)"] = (base, {"X x first quarter": "No", "Bank and quarter fixed effects": "Yes"})
        models[f"{short} (b)"] = (seasonal, {"X x first quarter": "Yes", "Bank and quarter fixed effects": "Yes"})

    df, note = regression_table(
        models, ["x_crisis", "x_q1"],
        "Dependent variables: quarterly growth (100 x log change) of total, uninsured and insured "
        "deposits, winsorized at 1%/99% per quarter, and a 0/1 dummy for losing more than 5% of "
        "deposits (linear probability model). X = uninsured share in Dec 2022, per 10 points. "
        "All columns: bank fixed effects, quarter fixed effects, controls from the previous quarter, "
        "and Dec 2022 controls x crisis. SEs clustered by bank.",
        r2_label="R-squared (within)")
    text = save_table("table3_main_panel_did",
                      "Table 3. Main result: difference-in-differences with bank and quarter fixed effects",
                      df, note)
    return text, fits


def table_event_study(panel):
    # Dec 2022 is the omitted quarter
    quarters = [q for q in sorted(panel["q"].unique()) if q != BASE_QUARTER]
    terms = []
    for q in quarters:
        name = f"ev_{q}"
        panel[name] = panel["x"] * (panel["q"] == q)
        terms.append(name)
    pre = [t for t in terms if pd.Period(t[3:]) < BASE_QUARTER]
    pre_no_covid = [t for t in pre if pd.Period(t[3:]) >= pd.Period("2021Q1")]

    coefs, tests = [], []
    for y in ["dep_growth_w", "unins_growth_w", "ins_growth_w"]:
        m = panel_fe(f"{y} ~ {' + '.join(terms)} + {CONTROLS}", panel.dropna(subset=[y]))
        coefs += [{"outcome": OUTCOMES[y], "quarter": t[3:], "coef": m.params[t], "se": m.std_errors[t]}
                  for t in terms]
        coefs.append({"outcome": OUTCOMES[y], "quarter": str(BASE_QUARTER), "coef": 0.0, "se": 0.0})

        f_all, q_all, p_all = joint_f_test(m, pre)
        f_21, q_21, p_21 = joint_f_test(m, pre_no_covid)
        svb = f"ev_{SVB_QUARTER}"
        tests.append({
            "Outcome": OUTCOMES[y],
            "b(Mar 2023)": f"{m.params[svb]:.3f}{stars(m.pvalues[svb])}",
            "SE": f"({m.std_errors[svb]:.3f})",
            "Largest pre-SVB |b|": f"{m.params[pre].abs().max():.3f}",
            f"F: all {q_all} pre-quarters = 0": f"{f_all:.2f} (p={p_all:.3f})",
            f"F: {q_21} pre-quarters 2021-22 = 0": f"{f_21:.2f} (p={p_21:.3f})",
        })

    coefs = pd.DataFrame(coefs)
    coefs = coefs.assign(_q=coefs["quarter"].apply(pd.Period)).sort_values(["outcome", "_q"]).drop(columns="_q")
    coefs.to_csv(OUT / "event_study_coefficients.csv", index=False)

    note = ("Event study with bank and quarter fixed effects; X = uninsured share in Dec 2022 (per 10 pts) "
            "interacted with each quarter, Dec 2022 left out. Controls from the previous quarter. "
            "SEs clustered by bank. F = Wald statistic / q with the clustered covariance matrix; "
            "the 2021-22 test leaves out the COVID quarters of 2020. "
            "All coefficients: results/event_study_coefficients.csv.")
    text = save_table("table4_event_study", "Table 4. Event study and pre-trend F-tests", pd.DataFrame(tests), note)
    return text, coefs


def table_large_outflows(cs, panel_lpm):
    rows = []
    for label, g in [("Crisis", cs[cs["crisis"] == 1]), ("Placebo", cs[cs["crisis"] == 0])]:
        g = g.dropna(subset=["outflow5"])
        f = f"outflow5 ~ x10 + {CONTROLS}"
        lpm = smf.ols(f, g).fit(cov_type="HC1")
        probit = smf.probit(f, g).fit(disp=0).get_margeff().summary_frame().loc["x10"]
        logit = smf.logit(f, g).fit(disp=0).get_margeff().summary_frame().loc["x10"]
        rows.append({
            "Sample": label,
            "LPM": f"{lpm.params['x10']:.4f}{stars(lpm.pvalues['x10'])}", "LPM SE": f"({lpm.bse['x10']:.4f})",
            "Probit AME": f"{probit['dy/dx']:.4f}{stars(probit['Pr(>|z|)'])}",
            "Probit SE": f"({probit['Std. Err.']:.4f})",
            "Logit AME": f"{logit['dy/dx']:.4f}{stars(logit['Pr(>|z|)'])}",
            "Logit SE": f"({logit['Std. Err.']:.4f})",
            "Share with outflow": f"{g['outflow5'].mean():.3f}", "N": f"{len(g):,}",
        })

    s = cs.dropna(subset=["outflow5"])
    did = smf.ols(f"outflow5 ~ x10 * crisis + ({CONTROLS}) * crisis", s).fit(
        cov_type="cluster", cov_kwds={"groups": s["CERT"]})
    rows.append({"Sample": "Crisis minus placebo (LPM DiD)",
                 "LPM": f"{did.params['x10:crisis']:.4f}{stars(did.pvalues['x10:crisis'])}",
                 "LPM SE": f"({did.bse['x10:crisis']:.4f})", "N": f"{int(did.nobs):,}"})
    rows.append({"Sample": "Panel DiD, 15 quarters (Table 3)",
                 "LPM": f"{panel_lpm.params['x_crisis']:.4f}{stars(panel_lpm.pvalues['x_crisis'])}",
                 "LPM SE": f"({panel_lpm.std_errors['x_crisis']:.4f})", "N": f"{int(panel_lpm.nobs):,}"})

    note = ("Dependent variable = 1 if the bank lost more than 5% of its deposits in the quarter. "
            "Coefficients = change in probability for +10 pts of uninsured share (0.01 = 1 percentage point). "
            "AME = average marginal effect. All models include the controls. HC1 robust SEs; "
            f"DiD rows clustered by bank. {STARS_NOTE}")
    return save_table("table5_large_outflows", "Table 5. Probability of a large outflow: LPM, probit, logit",
                      pd.DataFrame(rows).fillna(""), note)


def table_interactions(panel, n_large):
    # X x Large and X x Loss don't vary over time -> absorbed by bank FE
    models = {}
    for y in ["dep_growth_w", "unins_growth_w", "ins_growth_w"]:
        s = panel.dropna(subset=[y])
        short = OUTCOMES[y].replace(" deposits", "")
        models[f"{short}: size"] = (panel_fe(
            f"{y} ~ x_crisis + x_large_crisis + large_crisis + {CONTROLS} + {CONTROLS_X_CRISIS}", s), {})
        models[f"{short}: losses"] = (panel_fe(
            f"{y} ~ x_crisis + x_loss_crisis + loss_crisis + {CONTROLS} + {CONTROLS_X_CRISIS}", s), {})
    df, note = regression_table(
        models, ["x_crisis", "x_large_crisis", "large_crisis", "x_loss_crisis", "loss_crisis"],
        f"Large bank = assets above $1 billion in Dec 2022 ({n_large:,} banks). Unrealized loss = "
        "[(HTM cost - HTM fair value) + (AFS cost - AFS fair value)] / equity, Dec 2022, per 50 points. "
        "Bank and quarter fixed effects, controls, Dec 2022 controls x crisis. SEs clustered by bank.",
        r2_label="R-squared (within)")
    return save_table("table6_interactions", "Table 6. Who ran? Size and unrealized losses", df, note)


def table_robustness(panel):
    rhs = f"{CONTROLS} + {CONTROLS_X_CRISIS}"
    specs = [
        ("Baseline (Table 3, column a)", lambda y, s: panel_fe(f"{y} ~ x_crisis + {rhs}", s)),
        ("+ X x first quarter (seasonality)", lambda y, s: panel_fe(f"{y} ~ x_crisis + x_q1 + {rhs}", s)),
        ("+ X x linear trend", lambda y, s: panel_fe(f"{y} ~ x_crisis + x_q1 + x_trend + {rhs}", s)),
        ("First quarters only (2021, 2022, 2023)",
         lambda y, s: panel_fe(f"{y} ~ x_crisis + {rhs}", s[s["quarter_of_year"] == 1])),
        ("Drop likely mergers (assets +20% in a quarter)",
         lambda y, s: panel_fe(f"{y} ~ x_crisis + {rhs}", s[s["merger"] == 0])),
        ("State x quarter fixed effects",
         lambda y, s: panel_fe(f"{y} ~ x_crisis + {rhs}", s, absorb="state_q")),
        ("SEs clustered by state",
         lambda y, s: panel_fe(f"{y} ~ x_crisis + {rhs}", s, cluster="state")),
        ("X from previous quarter (not Dec 2022)",
         lambda y, s: panel_fe(f"{y} ~ xlag_crisis + xlag + {rhs}", s)),
        ("Banks above $1 billion only",
         lambda y, s: panel_fe(f"{y} ~ x_crisis + {rhs}", s[s["large_dec22"] == 1])),
        ("Not winsorized", None),
    ]
    rows = []
    for label, fit in specs:
        row = {"Specification": label}
        for y, name in OUTCOMES.items():
            if fit is None:
                raw = y.replace("_w", "")
                m = panel_fe(f"{raw} ~ x_crisis + {rhs}", panel.dropna(subset=[raw]))
            else:
                m = fit(y, panel.dropna(subset=[y]))
            key = "xlag_crisis" if "xlag_crisis" in m.params.index else "x_crisis"
            row[name] = f"{m.params[key]:.3f}{stars(m.pvalues[key])} ({m.std_errors[key]:.3f})"
        rows.append(row)
    note = ("Each cell is b1 (uninsured share x crisis, per 10 pts) with its SE. All rows: bank fixed effects, "
            "quarter fixed effects (or state x quarter), controls. SEs clustered by bank unless stated. "
            f"{STARS_NOTE}")
    return save_table("table7_robustness", "Table 7. Robustness checks", pd.DataFrame(rows), note)


BLUE, GREY, RED = "#2E5EAA", "#9AA3AE", "#C0392B"
DECILES = np.arange(1, 11)


def figure_quartile_paths():
    g = pd.read_csv(DATA / "deposits_by_group.csv", parse_dates=["qdate"])
    colors = {1: "#A9C4E8", 2: "#6F9AD3", 3: "#3C6FB8", 4: "#0B3A82"}
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for quartile, sub in g.sort_values("qdate").groupby("x_quartile"):
        suffix = " (lowest uninsured)" if quartile == 1 else " (highest)" if quartile == 4 else ""
        ax.plot(sub["qdate"], sub["median_dep_change"], marker="o", ms=3, color=colors[quartile],
                label=f"Q{quartile}{suffix}")
    ax.axvline(pd.Timestamp("2023-03-10"), color=RED, ls="--", lw=1)
    ax.text(pd.Timestamp("2023-03-20"), ax.get_ylim()[0] + 2, "SVB fails", color=RED, fontsize=9)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_ylabel("Median deposit change vs Dec 2022 (%)")
    ax.set_title("Total deposits by uninsured-deposit quartile, 2020-2023")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_deposits_by_group.png")
    plt.close(fig)


def figure_outflows_by_decile(cs):
    cs = cs.copy()
    cs["decile"] = cs.groupby("period")["uninsured_share"].transform(lambda x: pd.qcut(x, 10, labels=False) + 1)
    rate = cs.pivot_table(index="decile", columns="period", values="outflow5", aggfunc="mean") * 100
    rate.to_csv(OUT / "outflow_rate_by_decile.csv")

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.bar(DECILES - 0.2, rate["placebo"], 0.4, color=GREY, label="Placebo (Q1 2022)")
    ax.bar(DECILES + 0.2, rate["crisis"], 0.4, color=BLUE, label="Crisis (Q1 2023)")
    ax.set_xticks(DECILES)
    ax.set_xlabel("Uninsured deposit share decile (1 = lowest)")
    ax.set_ylabel("% of banks losing > 5% of deposits")
    ax.set_title("Large deposit outflows were concentrated in high-uninsured banks")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_large_outflows_by_decile.png")
    plt.close(fig)


def figure_event_study(coefs):
    panels = [("unins_growth_w", RED), ("ins_growth_w", BLUE), ("dep_growth_w", "#333333")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharex=True)
    for ax, (y, color) in zip(axes, panels):
        t = coefs[coefs["outcome"] == OUTCOMES[y]].reset_index(drop=True)
        pos = np.arange(len(t))
        ax.errorbar(pos, t["coef"], yerr=1.96 * t["se"], fmt="o", color=color, ecolor=GREY, capsize=2, ms=4)
        ax.axhline(0, color="black", lw=0.6)
        ax.axvline(t.index[t["quarter"] == str(SVB_QUARTER)][0] - 0.5, color=RED, ls="--", lw=1)
        ax.set_xticks(pos[::2])
        ax.set_xticklabels(t["quarter"][::2], rotation=60, fontsize=7)
        ax.set_title(OUTCOMES[y], fontsize=10)
    axes[0].set_ylabel("Extra growth for +10 pts uninsured (%)")
    fig.suptitle("Event study with bank and quarter fixed effects (Dec 2022 = 0), 95% CI", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_event_study.png")
    plt.close(fig)


def figure_uninsured_vs_insured(pn):
    # no regression here, just means: Q1 2023 minus the usual Q1 (2021-22)
    decile = pd.qcut(pn["x_dec22"].rank(method="first"), 10, labels=False) + 1
    first_q = pn["quarter_of_year"] == 1
    means = (pn[first_q]
             .groupby([decile[first_q], pn.loc[first_q, "q"] == SVB_QUARTER])[["unins_growth_w", "ins_growth_w"]]
             .mean().unstack())
    diff = pd.DataFrame({
        "Uninsured deposits": means[("unins_growth_w", True)] - means[("unins_growth_w", False)],
        "Insured deposits": means[("ins_growth_w", True)] - means[("ins_growth_w", False)],
    })
    diff.index.name = "decile"
    diff.to_csv(OUT / "q1_2023_vs_normal_q1_by_decile.csv")

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.bar(DECILES - 0.2, diff["Uninsured deposits"], 0.4, color=RED, label="Uninsured deposits")
    ax.bar(DECILES + 0.2, diff["Insured deposits"], 0.4, color=BLUE, label="Insured deposits")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(DECILES)
    ax.set_xlabel("Uninsured deposit share decile, Dec 2022 (1 = lowest)")
    ax.set_ylabel("Mean growth, Q1 2023 minus Q1 2021-22 (pts)")
    ax.set_title("Q1 2023 vs a normal first quarter: the more uninsured deposits a bank had,\n"
                 "the more uninsured money left and the more insured money grew", fontsize=10)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG / "fig4_uninsured_vs_insured.png")
    plt.close(fig)


def export_powerbi(pn, coefs, fits):
    # everything the Power BI dashboard reads, in results/powerbi/
    pbi = OUT / "powerbi"
    pbi.mkdir(exist_ok=True)

    # 1. average growth by quartile and quarter
    quartile = pd.qcut(pn["x_dec22"].rank(method="first"), 4, labels=False) + 1
    names = {1: "Q1 lowest uninsured", 2: "Q2", 3: "Q3", 4: "Q4 highest uninsured"}
    out = (pn.assign(x_quartile=quartile)
             .groupby(["qdate", "x_quartile"])
             .agg(nb_banks=("CERT", "size"),
                  total_growth=("dep_growth_w", "mean"),
                  uninsured_growth=("unins_growth_w", "mean"),
                  insured_growth=("ins_growth_w", "mean"),
                  share_lost_5pct=("outflow5", "mean"))
             .reset_index())
    out["quarter"] = out["qdate"].dt.to_period("Q").astype(str)
    out["group"] = out["x_quartile"].map(names)
    out["share_lost_5pct"] *= 100
    out.round(3).to_csv(pbi / "by_quartile.csv", index=False)

    # 2. event study coefficients with 95% CI
    ev = coefs.copy()
    ev["qdate"] = ev["quarter"].apply(lambda q: pd.Period(q).end_time.normalize())
    ev["ci_low"] = ev["coef"] - 1.96 * ev["se"]
    ev["ci_high"] = ev["coef"] + 1.96 * ev["se"]
    ev["period"] = np.select([ev["quarter"] < str(SVB_QUARTER), ev["quarter"] == str(SVB_QUARTER)],
                             ["Before SVB", "SVB quarter"], "After SVB")
    ev.round(4).to_csv(pbi / "event_study.csv", index=False)

    # 3. headline numbers for the KPI cards (Table 3, column a)
    rows = []
    for y, label in OUTCOMES.items():
        m = fits[y]
        scale = 100 if y == "outflow5" else 1         # probability -> percentage points
        rows.append({"outcome": label,
                     "effect": m.params["x_crisis"] * scale,
                     "se": m.std_errors["x_crisis"] * scale,
                     "p_value": m.pvalues["x_crisis"],
                     "stars": stars(m.pvalues["x_crisis"]),
                     "card": f"{m.params['x_crisis'] * scale:+.2f}{stars(m.pvalues['x_crisis'])}"})
    pd.DataFrame(rows).round(4).to_csv(pbi / "headline.csv", index=False)


def main():
    plt.rcParams.update({"figure.dpi": 150, "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False})

    cs = load_two_period()
    pn = load_panel()
    panel = pn.set_index(["CERT", "qdate"]).dropna(subset=CONTROL_VARS + ["x"])
    n_large = int(pn.drop_duplicates("CERT")["large_dec22"].sum())

    tables = [table_summary(pn), table_two_period(cs)]
    main_text, main_fits = table_main(panel)
    event_text, event_coefs = table_event_study(panel)
    tables += [
        main_text,
        event_text,
        table_large_outflows(cs, main_fits["outflow5"]),
        table_interactions(panel, n_large),
        table_robustness(panel),
    ]

    figure_quartile_paths()
    figure_outflows_by_decile(cs)
    figure_event_study(event_coefs)
    figure_uninsured_vs_insured(pn)
    export_powerbi(pn, event_coefs, main_fits)

    (OUT / "all_tables.md").write_text("# Regression results\n\n" + "\n\n".join(tables))
    print("Done. Tables and figures are in", OUT)


if __name__ == "__main__":
    main()
