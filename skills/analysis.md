# Data analysis

Start by defining the question behind the requested artifact. Separate:

- **Magnitude:** How much? What is the total or average?
- **Change:** How does a value move over time or across periods?
- **Comparison:** Which categories are highest, lowest, or materially different?
- **Distribution:** Where are values concentrated or unusually variable?
- **Relationship:** Do two numeric measures move together? Do not infer causality.
- **Composition:** Which share of the whole belongs to each category?

## Analysis workflow

1. Profile row count, field coverage, missingness, cardinality, and data types.
2. Detect at least one time, category, geographic, identifier, and numeric field role.
3. Verify units and date granularity before aggregating.
4. Select metrics with explicit denominators and aggregation functions.
5. Compare like periods and like populations; disclose date-range or filter changes.
6. Check whether top results are driven by low-volume categories.
7. Inspect IQR outliers and duplicates without removing them by default.
8. Report uncertainty and limitations rather than filling gaps with assumptions.

## KPI selection

Prefer 3–6 KPIs. Include a headline volume or outcome, one or two trend or comparison measures, and one data-quality indicator only when relevant to the audience.

Do not create KPIs by combining fields with incompatible units. Label formulas in plain language and preserve the raw values in the source. For example, distinguish gross sales, net sales, quantity, and average order value instead of presenting a single ambiguous “sales” metric.

## Findings

Describe results by scale and change:

- State the observed value and period.
- State the comparison baseline.
- Identify the largest driver only when the aggregation supports it.
- Call the result descriptive, correlational, or causal only according to the evidence.
- Avoid unsupported recommendations; make next questions explicit.
