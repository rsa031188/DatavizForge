# Profiling and treatment

Run a profile before creating visualizations. Include row/column counts, column names and inferred types, missing-value counts and rates, exact duplicate-row count, numeric summaries, and IQR outlier counts.

The normalizer only parses date columns when the name suggests date/time or the input is otherwise a strong date signal; currency-like values are parsed when the name or symbols provide a strong signal. Require at least 80% successful conversion among non-empty values. List each transformation with the affected column. If conversion confidence is low, keep the values unchanged and state the limitation.

Do not automatically remove duplicates or outliers, impute missing values, rename fields, or convert ambiguous units. Deliver the quality report as JSON or a clear equivalent with a headline, explicit changes, and raw/normalized profile snapshots.
