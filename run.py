"""Find the tipping point and test temporary subsidies. Writes to results/."""
from dataclasses import replace
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from model import Params, bisect, simulate

BASE = Params()


def takes_off(p):
    return simulate(p)["final_adoption"] > 0.5


def tipping_point(p):
    """Lowest starting adoption from which the market takes off."""
    return bisect(lambda a: takes_off(replace(p, initial_adoption=a)), 0.01, 0.99, 0.001)


def shortest_subsidy(level, p=BASE):
    """Fewest months of subsidy that make the market take off, max 120."""
    return bisect(lambda m: takes_off(replace(p, subsidy=level, subsidy_months=m)),
                  0, 120, 0.1)


def main():
    out = Path("results")
    out.mkdir(exist_ok=True)

    cases = {"Base case": {}, "Fixed cost -25%": dict(fixed_cost=15_000),
             "Fixed cost +25%": dict(fixed_cost=25_000),
             "New material price +10%": dict(new_price=165),
             "Supply -25%": dict(supply=300)}
    rows = []
    for name, change in cases.items():
        p = replace(BASE, **change)
        tp = tipping_point(p)
        high = simulate(replace(p, initial_adoption=0.9))["final_adoption"]
        rows.append(dict(case=name, tipping_point=tp, long_run_adoption=high))
    tips = pd.DataFrame(rows).round(3)
    tips.to_csv(out / "tipping_points.csv", index=False)
    print(tips.to_string(index=False))

    rows = []
    for level in (20, 40, 60, 80, 100, 120):
        months = shortest_subsidy(level)
        paid = None if months is None else simulate(
            replace(BASE, subsidy=level, subsidy_months=months))["subsidy_paid"]
        rows.append(dict(subsidy_eur_per_t=level, months_needed=months, total_eur=paid))
    subs = pd.DataFrame(rows).astype(float).round({"months_needed": 1, "total_eur": -2})
    subs.to_csv(out / "subsidies.csv", index=False)
    print(subs.to_string(index=False))

    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for start in (0.2, 0.3, 0.4, 0.5, 0.6, 0.8):
        h = pd.DataFrame(simulate(replace(BASE, initial_adoption=start))["history"])
        colour = "#1f6f8b" if h.adoption.iloc[-1] > 0.5 else "#c8553d"
        a.plot(h.month / 12, h.adoption * 100, color=colour)
    a.axhline(tips.tipping_point[0] * 100, color="grey", ls="--", lw=1)
    a.set(title="Without subsidy: the start decides", xlabel="Years",
          ylabel="Adoption (%)", ylim=(0, 100))
    for months, colour in ((3, "#c8553d"), (5, "#1f6f8b")):
        h = pd.DataFrame(simulate(replace(BASE, subsidy=80, subsidy_months=months))["history"])
        b.plot(h.month / 12, h.adoption * 100, color=colour,
               label=f"€80/t for {months} months")
    b.set(title="Temporary subsidy, starting at 25%", xlabel="Years")
    b.legend(frameon=False)
    for ax in (a, b):
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "tipping_point.png", dpi=160)


if __name__ == "__main__":
    main()
