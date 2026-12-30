# Reuse tipping point

"A small system dynamics model, written in plain Python, that asks one question:"
"when does a market for reused building material grow on its own, and when does"
it collapse?

**This is a learning prototype. All inputs are illustrative and nothing is
"calibrated to real data, so read the results as model behaviour, not forecasts.**"

## How it works

The model has two stocks:

- **Inventory:** tonnes stored at a reuse hub. Salvaged material flows in; sales
  and expired material flow out.
- **Adoption:** the share of material demand that asks for reused material.

They are linked by two feedback loops:

"- **Reinforcing:** more sales spread the hub's fixed cost over more tonnes, so"
"  the unit cost falls, reuse looks cheaper and adoption rises. It also works in"
  reverse.
"- **Balancing:** when demand outgrows salvaged supply, orders go unfilled and"
  adoption stops rising.

The key equations:

    unit_cost       = variable_cost + fixed_cost / sales - subsidy
    price_appeal    = logistic(sensitivity * (new_price - unit_cost))
    target          = price_appeal * fill_rate
    adoption_change = (target - adoption) / adjust_months

## Results

![Tipping point](results/tipping_point.png)

"**There is a tipping point.** In the base case, a market starting below about"
"41% adoption collapses, and one starting above it settles near 82%."

| Case | Tipping point | Long-run adoption if it takes off |
|---|---|---|
| Base case | 41% | 82% |
| Fixed cost -25% | 27% | 84% |
| Fixed cost +25% | 64% | 77% |
| New material price +10% | 34% | 85% |
| Supply -25% | 41% | 65% |

"**A temporary subsidy can be enough, but not if it is too small.** Starting at"
25% adoption:

| Subsidy per tonne sold | Months needed | Total cost |
|---|---|---|
| €20 or €40 | Never enough within 10 years | - |
"| €60 | 5.2 | €49,000 |"
"| €80 | 3.6 | €47,000 |"
"| €100 | 3.1 | €52,100 |"
"| €120 | 3.0 | €59,800 |"

## Run it

    pip install -r requirements.txt
    python -m pytest
    python run.py

"The tests check that material is conserved, stocks stay within their limits,"
"the market behaves differently on each side of the tipping point, and a smaller"
time step gives the same answer.

## Limitations

"- One hub, one generic material, constant supply and demand."
"- Buyers react only to price and availability, and are treated as one average."
"- The hub sells at cost, and its capacity and fixed cost never change."
"- The exact thresholds depend on the assumed inputs, especially fixed cost."
