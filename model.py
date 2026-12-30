"""System dynamics model of a reuse hub's market, with a tipping point.

Two stocks: hub inventory (tonnes) and adoption (share of demand that asks for
reused material). Time is in months. All values are illustrative.
"""
from dataclasses import dataclass
from math import exp


@dataclass(frozen=True)
class Params:
    supply: float = 400            # salvaged material offered, t/month
    demand: float = 500            # total material demand, t/month
    capacity: float = 600          # hub storage, t
    handling_months: float = 0.5   # minimum time to turn stock into sales
    shelf_months: float = 12       # average time before stock is recycled
    fixed_cost: float = 20_000     # hub cost, EUR/month
    variable_cost: float = 60      # collection and handling, EUR/t
    new_price: float = 150         # price of new material, EUR/t
    sensitivity: float = 0.05      # how strongly buyers react to price, per EUR/t
    adjust_months: float = 12      # how slowly buyers change habits
    subsidy: float = 0             # EUR/t sold
    subsidy_months: float = 0      # subsidy runs from month 0 to here
    initial_adoption: float = 0.25
    initial_inventory: float = 100


def flows(p, t, inventory, adoption):
    """All flows for the current state of the two stocks."""
    wanted = p.demand * adoption
    sales = min(wanted, inventory / p.handling_months)
    expired = inventory / p.shelf_months
    # Accept all supply until full, then only what replaces the outflow.
    room = max(0.0, p.capacity - inventory)
    inflow = min(p.supply, room / p.handling_months + sales + expired)

    subsidy = p.subsidy if t < p.subsidy_months else 0.0
    unit_cost = p.variable_cost + p.fixed_cost / max(sales, 1.0) - subsidy
    saving = p.new_price - unit_cost
    price_appeal = 1 / (1 + exp(-max(-60.0, min(60.0, p.sensitivity * saving))))
    fill_rate = sales / wanted if wanted > 0 else 1.0
    target = price_appeal * fill_rate
    return dict(inflow=inflow, sales=sales, expired=expired, unit_cost=unit_cost,
                subsidy_paid=subsidy * sales,
                adoption_change=(target - adoption) / p.adjust_months)


def simulate(p=Params(), months=180, steps_per_month=20):
    """Euler integration: new stock = old stock + dt * net flow."""
    dt = 1 / steps_per_month
    inventory, adoption = p.initial_inventory, p.initial_adoption
    totals = dict(inflow=0.0, sales=0.0, expired=0.0, subsidy_paid=0.0)
    history = []
    for i in range(months * steps_per_month):
        t = i / steps_per_month
        f = flows(p, t, inventory, adoption)
        if i % steps_per_month == 0:
            history.append(dict(month=t, inventory=inventory, adoption=adoption,
                                sales=f["sales"], unit_cost=f["unit_cost"]))
        inventory += dt * (f["inflow"] - f["sales"] - f["expired"])
        adoption += dt * f["adoption_change"]
        for k in totals:
            totals[k] += dt * f[k]
    return dict(history=history, final_adoption=adoption,
                final_inventory=inventory, **totals)


def bisect(succeeds, low, high, tolerance):
    """Smallest value for which succeeds(value) is true, or None."""
    if not succeeds(high):
        return None
    if succeeds(low):
        return low
    while high - low > tolerance:
        mid = (low + high) / 2
        low, high = (low, mid) if succeeds(mid) else (mid, high)
    return high
