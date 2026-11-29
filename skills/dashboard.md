# Dashboard generation

Create a single HTML file with embedded styles, chart library, data, and interaction logic so the dashboard works offline. Use the supplied theme JSON; prefer the `modern` palette and system/Inter font stack. Include 3–6 useful KPIs and at least three complementary visualizations when the data supports them, plus an interactive categorical filter where possible.

Choose charts from field types: a time trend for date plus numeric fields, a ranked category comparison for categorical plus numeric fields, a histogram for numeric distributions, a share chart for categorical composition, and a scatter plot for two numeric variables. Tooltips, legends, responsive layout, reduced-motion support, accessible labels, source attribution, and generation time are expected. Do not fabricate data to satisfy a chart count; if the dataset is too small or has too few usable fields, disclose repeated/fallback views.

Use Vizzu only when a presentation/demo or animated narrative is specifically requested and the implementation is available. Otherwise, Chart.js native interactions and modest entrance animation are sufficient.
