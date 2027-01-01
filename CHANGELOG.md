# Changelog

What changed for people who use bplot. Add each change under Unreleased when you make it. The notes of a release on
GitHub come from its section here.

## Unreleased

## 0.5.1 - 2027-01-02

bplot 0.5.1 fixes a plot that could use all the memory of the computer, and writes the names of ellipses, density lines and cumulative curves beside them.

### Check these charts from 0.5.0

- **Names of ellipses and densities.** A `text` after an `ellipse`, or after a `contour` with the `density` stat, writes the name of each group beside its outline, and outside the others if there is room. After a `contour` with `color`, it drew nothing and there was no legend either. After an `ellipse`, names were at a point of the data, sometimes closer to another ellipse.
- **Names of cumulative curves.** A `text` after an `ecdf` writes the name of each curve where it ends. The names were left out, with a warning about their size.
- **Shares on a log or logit axis.** A `text` with the `fill` position on a `log` axis could use all the memory of the computer, and on a `logit` axis the plot made no sense. Both are now the error `wrong_scale`, as they were for bars.

### Other fixes

- `bplot schema` now has the limits that `bplot check` uses. It allowed 1 for `bands`, less than 100 for `bootstrap`, 0 for `bin_width` and `bandwidth`, and any two numbers for `size`, which were then errors.
- Errors name the chart of the spec. One about a `ridgeline` said `density`, one about a `step` or an `ecdf` said `line`, and one about a `hexbin` or a `contour` said `tile`.
- White points on a `hexbin` no longer give the warning `low_contrast`, which compared them with the background.

To build bplot from source, use Blood 0.0.30.

[Install or upgrade](https://github.com/guillechuma/bplot/blob/v0.5.1/README.md#install) · [Full changelog](https://github.com/guillechuma/bplot/compare/v0.5.0...v0.5.1)

## 0.5.0 - 2027-01-01

bplot 0.5.0 draws files that are larger than memory, and adds figures for science: density lines, ellipses, arrows, and square root and logit axes.

### Check these charts from 0.4.1

- **Ticks with a `format`.** With `{.0f}`, an axis with ticks at 0, 2.5, 5, 7.5 and 10 said 0, 3, 5, 8 and 10. An axis now has fewer ticks when the format would write some as another number: 0, 5 and 10. If fewer than two are left, the ticks get the digits that they need, and so do ticks that the spec chooses. Without a `format`, chosen ticks such as 1000.01 and 1000.02 were both written as 1000.
- **Errors of x.** A range with both `x` and `y` could draw the errors of x on the y axis without a word. That is now an error, `wrong_axis`, which says how to write it.
- **Zero on a log axis.** A rule or band at 0 stretched the axis from 10⁻³²⁰ to 10³⁰⁰, with all points on one spot. A band from 0 now reaches to the edge of the plot, and a rule, point or text at 0 is an error.
- **Color scales.** A log color scale of negative numbers drew colors that meant nothing, and one with a 0 used all the memory it could get. A color `domain` with its ends swapped or equal, or with dates for numbers, was drawn wrong. All are now errors.
- **Densities of percent on a symlog axis** end at 100%.

### Files larger than memory

Histograms, counts, sums, means, straight trends, tiles and hexbins no longer read a large file into memory. Counting 100 million rows of a 2.7 GB CSV file takes about 4 seconds and 40 MB. The plot and the report are the same as before, and there is nothing to set.

- It works for CSV and TSV files, also with gzip, and for Parquet files. It works with small multiples, figures, log and symlog axes, `domain`, dates and `fields`.
- Other plots keep only the columns that the spec names. A box plot of 10 million rows takes 420 MB instead of 940 MB. A histogram of a Parquet file with 21 columns and 1 million rows takes 0.09 s instead of 0.35 s.
- A straight trend of 10 million rows is about five times faster, and its sums keep twice the digits. The last digits of a slope, intercept or `r2` can differ from 0.4.1.

Some plots still need the whole file in memory, or all of its columns:

- Those with more than one layer, a `query`, `display_unit` or a second axis, and data from a pipe.
- CSV files under 8 MB, Parquet files under 524,288 rows, and histograms of fewer than 520,000 numbers without `bins` or `bin_width`.
- Columns with words, units or durations among the numbers, a `domain` of durations or of dates such as `25/12/2024`, and places that are written in two ways, such as `1` and `1.0`.
- Tiles with a `text` layer, with names sorted by a sum or mean, or with more than 100,000 tiles.
- A plot with `facts`, or with a bracket that tests groups, keeps all columns.

Two cases are slower. A histogram of a `.csv.gz` with many columns can take a fifth longer. A file with a mistake near its end is read two or three times before the error comes, which for gzip can take five times as long.

### Where points are common

A `contour` with `"stat": "density"` draws lines around the places where points are closest together, for each color and panel. Each line holds a share of the points: 25%, 50% and 75%, or the ones in `shares`. The report counts the points that really are inside. Each group needs 10 rows. See the recipe `clusters`.

### Ellipses

`{"geom": "ellipse"}` draws an ellipse for each color and panel. Another point of the same normal cloud is inside with a chance of 95%, or the ones in `shares`. With `"stat": "mean"` it is for the mean instead, with 95% confidence (Hotelling's region). The report always says which. See the recipe `ellipses`.

- With few points, the ellipse is larger, because they don't tell exactly where the cloud is. Other tools often leave that out: with 8 points, their ellipse for 95% holds a new point in 82% or 91% of cases.
- A warning names the groups that clearly aren't like one normal cloud. Small groups can't tell.
- Each group needs 5 rows that aren't all on one line.

### Arrows

`{"geom": "arrow"}` draws an arrow at each place, such as for wind or currents (a quiver plot). Two new channels, `u` and `v`, say how far it goes toward larger x and larger y, in the same unit. A reference arrow in the legend says how long a round number is, such as 10 m/s. On a reversed axis of numbers or dates, such as depth, arrows point the other way as well. See the recipe `winds`.

### Square root and logit axes

Two new choices for the `type` of an axis. Trends, bins, densities, boxes and ellipses use the steps of the axis.

- `sqrt` is for numbers such as counts, where a few are much larger than the rest. Negative numbers mirror the others. Stacked bars are an error, because the length of a part would depend on what is under it.
- `logit` is for shares between 0 and 1, such as a dose and its response. 1% and 99% are as far from 50%. Rows with exactly 0 or 1 have no place there, and the report counts them. Percent has to be divided by 100.0 in `query`. See the recipe `dose-response`.

### Scientific notation and recipes

A `format` with `e` writes powers of ten: `{.2e}` shows 1500000 as 1.50×10⁶, and `{e}` writes 10⁻³ on an axis.

`bplot guide recipes` has four more charts: `volcano`, `agreement` for a Bland–Altman plot, `both-errors` for error bars in both directions, and `stems` for a stem plot. `aes` can be left out of the plot when its layers have their own.

### Data from a pipe

`bplot draw -` and `bplot show -` now plot data from standard input when flags say what to plot. A JSON spec there works as before. From the repository root, try

```sh
grep -v Gentoo examples/penguins.csv | bplot draw - --x species --y body_mass_g --geom box -o mass.png
```

### Fixes

- A trend on a log y axis no longer crashes when its 95% band is wider than the numbers a computer can hold.
- A mean, sum, median or range of a column such as `Águila` or `Økonomi` no longer stops the program.
- A blank line in a CSV file is left out, and no longer stops with `uneven_row`. In a file with one column it is a missing value.
- A zero written in a `query`, such as `0 AS zero` for the lower edge of an area, no longer gives an `all_zero` warning.
- A trend that leaves out groups with too few places names them by color, `group` and panel.
- Ticks that the spec chooses for a log axis are written as 0.01, 1 and 100, and no longer as 0.01, 1.00 and 100.00. The note about bins on a log axis no longer suggests `bin_width`, which is an error there.

The program is 8% smaller. To build bplot from source, use Blood 0.0.30.

[Install or upgrade](https://github.com/guillechuma/bplot/blob/v0.5.0/README.md#install) · [Charts](https://github.com/guillechuma/bplot/blob/v0.5.0/docs/guide/charts.md) · [Statistics](https://github.com/guillechuma/bplot/blob/v0.5.0/docs/guide/stats.md) · [Full changelog](https://github.com/guillechuma/bplot/compare/v0.4.1...v0.5.0)

## 0.4.1 - 2026-12-30

bplot 0.4.1 fixes three results that could be wrong in 0.4.0 and adds correlations to SQL.

### Check these charts from 0.4.0

- **Units from column names.** `height_in_m` was read as inches per meter, and `visits_per_day` as days. bplot now reads `height_in_m` as meters and gives `visits_per_day` no unit. Names ending in `_B`, `_J`, `_W` or `_day` no longer get a unit, and `_K` needs `temp` in the name. If a column such as `energy_J` lost its unit, set it with `--y-unit J` or in `fields`.
- **Weighted medians.** With equal weights such as 0.1, the median could be the next value up. It now equals the plain median.
- **Paired t-tests.** When every subject changed by the same amount, rounding could give a tiny p-value. bplot now refuses the test and says why.

### Correlations in SQL

`corr(x, y)` gives Pearson's correlation in `query` and in the `facts` that fill in titles. From the repository root, try

```sh
bplot describe examples/penguins.csv --rows 3 --query \
  "SELECT species, corr(body_mass_g, flipper_length_mm) AS r FROM data GROUP BY species"
```

Only rows with both values count, and it needs at least three. The result is empty when the values differ too little for their size to be accurate. See the [SQL guide](https://github.com/guillechuma/bplot/blob/v0.4.1/docs/guide/sql.md).

### Random samples that stay the same

`ORDER BY random() LIMIT 500` in a `query` now picks the same rows every time, so a chart of a sample can be drawn again. Before, each run picked others.

### Clearer errors

- An unknown SQL function with two or more values, such as `covar(x, y)`, is named in the error.
- Axis keys such as `min`, `max` and `limits` point to `domain`.
- A title can use `{best.revenue}` as well as `{best}` when a fact has one named column.

To build bplot from source, use Blood 0.0.28.

[Install or upgrade](https://github.com/guillechuma/bplot/blob/v0.4.1/README.md#install) · [Full changelog](https://github.com/guillechuma/bplot/compare/v0.4.0...v0.4.1)

## 0.4.0 - 2026-12-30

bplot 0.4.0 adds unit conversion, new ways to show uncertainty, and more chart types for exploring distributions and dense datasets.

### Plot measurements in the units you need

bplot recognizes column names like `flipper_length_mm` and `body_mass_g`. From the repository root, try plotting those measurements in centimeters and kilograms without editing the CSV.

```sh
bplot draw examples/penguins.csv \
  --x flipper_length_mm --x-display-unit cm \
  --y body_mass_g --y-display-unit kg \
  --color species -o penguins.svg
```

Layers sharing an axis now convert compatible measurements to a common unit and reject incompatible dimensions. You can also show equivalent values on a second axis, such as Fahrenheit alongside Celsius.

**For existing charts**, check columns with recognized unit suffixes. Conversion happens before statistics and scaling, so specify limits, ticks, bin widths and reference lines in the display unit. See the [units guide](https://github.com/guillechuma/bplot/blob/v0.4.0/docs/guide/units.md).

### Statistics and uncertainty

- Choose confidence levels for ranges and trends, or use reproducible percentile bootstrap intervals for group means.
- Weight observations in summaries and use effective sample size for weighted mean intervals.
- Match paired t-tests by subject, with checks for duplicate or incomplete pairs. Report signed mean differences and rank-biserial effect sizes.
- Choose how each layer handles missing values. Drop incomplete rows, stop with an error or leave gaps in lines.

### Charts and scales

- Compare distributions with empirical cumulative distribution plots, normal Q–Q plots and ridgelines.
- Show dense observations with hexagonal bins and gridded measurements with contour lines or filled bands.
- Draw step lines, set panel aspect ratios and use symmetric log scales for values that cross zero.

Try the [four-panel coffee example](https://github.com/guillechuma/bplot/blob/v0.4.0/cli/fixtures/distributions.json) with `bplot draw cli/fixtures/distributions.json -o coffee.png`.

### Performance and reproducibility

PNG export and tile rendering on large files are faster. Reports preserve more numeric precision, and `bplot check plot.json --resolved` records automatic unit choices for replay. All 46 gallery examples rendered byte-for-byte identically when replayed from their resolved specs.

[Install or upgrade](https://github.com/guillechuma/bplot/blob/v0.4.0/README.md#install) · [Statistics guide](https://github.com/guillechuma/bplot/blob/v0.4.0/docs/guide/stats.md) · [Full changelog](https://github.com/guillechuma/bplot/compare/v0.3.0...v0.4.0)

## 0.3.0 - 2026-12-28

### Chart suggestions for agents and Blood programs

`bplot suggest --json` now explains each recommendation with a stable `reason_code` and structured `evidence`. For overlapping points, you can see the fraction of point centers hidden by other marks. For repeated pairs, you can see how many distinct coordinates remain.

From the [0.3.0 source tree](https://github.com/guillechuma/bplot/tree/v0.3.0), try

```sh
bplot schema --suggest > suggestions.schema.json
bplot suggest examples/penguins.csv --x species --y body_mass_g --json > choices.json
bplot suggest examples/penguins.csv --x species --y body_mass_g --spec | bplot check -
```

The response schema covers both recommendations and errors. The [quick guide](https://github.com/guillechuma/bplot/blob/v0.3.0/docs/guide/quick.md#choosing-a-chart) shows how to select and render an alternative. Blood programs can now call [`bplot.suggest`](https://github.com/guillechuma/bplot/blob/v0.3.0/docs/architecture.md#calling-the-library) directly on a table.

### Statistical and reporting fixes

- JSON retains the computed precision of raw and adjusted p-values. Chart labels still round for readability.
- Welch’s test handles large common offsets more accurately.
- Fixed-width histograms place an observation on the final bin boundary in the bin starting there.
- Positive and negative zero share one position for grouping and subject checks.
- Point summaries preserve groups distinguished by shape.
- Column profiling skips missing and unreadable values, including all-missing selections.
- `suggest --save-spec` requires a `.json` path and cannot be combined with `--spec`.

### Performance and installation

Candidate checks reuse the input table. In a local Apple silicon benchmark with 100,000 rows and 40 columns, median peak resident memory fell from 117 MiB to 75 MiB across three runs. [Reproduce the benchmark](https://github.com/guillechuma/bplot/blob/v0.3.0/tools/bench_suggest.py).

Install or update on Linux x86-64, Linux ARM64 or Apple silicon macOS.

```sh
curl -fsSL https://github.com/guillechuma/bplot/releases/download/v0.3.0/install.sh | BPLOT_VERSION=0.3.0 sh
bplot --version
```

Downloads include SHA-256 checksums and the source commit.

[Full changelog](https://github.com/guillechuma/bplot/compare/v0.2.0...v0.3.0)

## 0.2.0 - 2026-12-28

### Chart suggestions

Give `bplot suggest` one or two columns. It examines the data, recommends a chart and explains why. Suggestions run offline.

Try it from the [v0.2.0 checkout](https://github.com/guillechuma/bplot/tree/v0.2.0).

```sh
bplot suggest examples/penguins.csv --x species --y body_mass_g --save-spec mass.json
bplot draw mass.json -o mass.png
```

![Penguin body mass by species, with individual observations over boxplots](https://raw.githubusercontent.com/guillechuma/bplot/v0.2.0/docs/penguin-mass.png)

Of 344 penguins, 342 have a recorded body mass. The dots show the individual measurements behind each box. The alternative is a violin plot with an inset box.

### Scripts and agents

- Use `--json` for column profiles, complete row counts, reasons, warnings and editable specs for each choice.
- Pipe `--spec` directly into `bplot check -` or `bplot draw - -o chart.png`.
- Override inferred types with `--x-type` and `--y-type`. Use `--group` for known subjects with repeated measurements.

See the [guide](https://github.com/guillechuma/bplot/blob/v0.2.0/docs/guide/quick.md#choosing-a-chart) and [agent skill](https://github.com/guillechuma/bplot/blob/v0.2.0/skills/bplot/SKILL.md).

### Chart diagnostics

Warnings account for the observations already visible in a chart. Reports identify the interval method used for each group. Suggestions check for overlapping points, missing subject IDs and changes to the number of observations drawn.

### Install or update

For Linux x86-64, Linux ARM64 and Apple silicon Macs, run

```sh
curl -fsSL https://github.com/guillechuma/bplot/releases/download/v0.2.0/install.sh | sh
```

Confirm with `bplot --version`. The downloads below include checksums.

[Full changelog](https://github.com/guillechuma/bplot/compare/v0.1.0...v0.2.0)

## 0.1.0 - 2026-12-28

First release for Apple silicon, Linux x86-64 and Linux ARM64. See the [installation instructions](https://github.com/guillechuma/bplot#install) and [chart gallery](https://github.com/guillechuma/bplot/tree/v0.1.0/examples).
