# Changelog

What changed for people who use bplot. Add each change under Unreleased when you make it. The notes of a release on
GitHub come from its section here.

## Unreleased

### Files larger than memory

Histograms and bars that count rows no longer read a large CSV or TSV file into memory. Neither do bars, points, lines and dashes with `"stat": "sum"` or `"mean"`, straight trends, and tiles and hexbins that count, add up or average. All of them can be small multiples, and have log or symlog axes and a `domain` of numbers or dates. Histograms, trends and tiles can be over dates and times. Columns can have a type, order, unit or format in `fields`, so a mean by weekday works from many dates. The plot and the report are the same, and there is nothing to set.

- This is for plots with one layer, without `query`, `display_unit` or a second axis, from a file of 8 MB or more. For a file compressed with gzip, its size once unpacked counts. A histogram without `bins` or `bin_width` needs 520,000 numbers that are drawn.
- A file is read once for all plots of a figure that use it. If one of them needs all rows, all are drawn from the whole file.
- Other plots of such files keep only the columns that the spec names, and free the text of the file before they draw. A box plot of 10 million rows takes 420 MB instead of 940 MB, and one of 1 million rows with 21 columns takes 52 MB instead of 326 MB. All columns are kept for a plot with a `query`, with `facts`, or with a bracket that tests groups, which looks through the others for subjects that are in both groups.
- Files compressed with gzip are unpacked piece by piece, in a second thread. A histogram of 10 million rows from a `.csv.gz` takes half the time, and 21 MB instead of 580 MB. One from a file with many columns can take a fifth longer than before. A plot that is read in pieces can come from more than 4 GB of unpacked data.
- From Parquet and Arrow files of any size, bplot decodes only the columns that the spec names, with the same exceptions. A histogram of a Parquet file with 21 columns and 1 million rows takes 0.09 s instead of 0.35 s, and 57 MB instead of 209 MB. In a Parquet file, a column that is damaged or stored in a way that bplot can't read only matters to a figure that names it. An Arrow file is still checked as a whole.
- The plots that are read in pieces from CSV files also are from Parquet files with 524,288 rows or more, one group of rows at a time, whatever the size of the file. Counting 10 million rows takes 0.33 s instead of 1.66 s, and 27 MB instead of 790 MB. That is with 1 million rows in each group, as pandas writes them. With all 10 million in one group, it takes 180 MB. Histograms and trends that use up to 8 million cells of the file keep them, because decoding them again would take longer than before.
- Dates with a time in Parquet and Arrow files are read faster. A density of 3 million of them takes a quarter less time.
- Standard input and pipes are still read whole.
- These also need every row:
  - A histogram or trend of a column with words, units or durations such as `5:30`, and sums and means of such numbers.
  - A `domain` of durations, and dates such as `25/12/2024`.
  - Tiles with a `text` layer in them, with names sorted by a sum or mean, or with more than 100,000 tiles in the grids of all panels.
  - A cell that can't be read as the type that `fields` sets for its column.
  - Sums, means and trends where one place, color or panel is written in two ways, such as `1` and `1.0` (but not `Jan` and `January`), or where two places have the same log.
- A file with a mistake near its end is read two or three times before the error comes. For gzip, that can take five times as long as before.

### Faster and more exact straight trends

A straight trend no longer sorts its points, which makes it about five times faster on 10 million rows. Its sums also keep twice the digits, so the order of the rows doesn't matter. The last digits of a slope, intercept or `r2` can differ from before.

### Data from a pipe

`bplot draw -` and `bplot show -` now plot data from standard input when flags say what to plot. A JSON spec on standard input works as before. From the repository root, try

```sh
grep -v Gentoo examples/penguins.csv | bplot draw - --x species --y body_mass_g --geom box -o mass.png
```

- Data on standard input without such flags gets an error with a command that draws it. Before, a CSV file only got "not JSON", and other data a command for a file that doesn't exist.
- More than 4 GB on standard input says so, instead of "check the path and its permissions".

### Fewer false warnings

A plain zero in the outermost `SELECT` of a `query`, such as `0 AS zero` for the lower edge of an area, no longer gives an `all_zero` warning. Zeros that the query works out still do, and so do zeros in a `UNION` or a subquery.

### Blank lines in a CSV file

A blank line, also at the end of a file, no longer stops with `uneven_row`. It is left out. In a file with one column it is a missing value.

### Trends on a log axis

A trend on a log y axis no longer crashes when its 95% band is wider than the numbers a computer can hold. That could happen to a smooth trend through as few as six ordinary points. The band now ends at the last place an axis can have.

### Column names that start with a letter such as Á

A mean, sum, median or range of a column whose name starts with a capital outside A to Z, such as `Águila` or `Økonomi`, stopped the program. Its axis title now says `Mean águila`.

### Scientific notation

A `format` with `e` writes powers of ten: `{.2e}` shows 1500000 as 1.50×10⁶, on axes, marks and legends, and in titles with `facts` as `{x:.2e}`. On an axis where every tick is a power of ten, `{e}` writes 10⁻³, 10⁻² and so on.

### Recipes for science

`bplot guide recipes` has four more charts: `volcano` for a volcano plot, `agreement` for a Bland–Altman plot, `both-errors` for error bars in both directions, and `stems` for a stem plot.

- `aes` can be left out of the plot when its layers have their own.
- A range that ends at the points of another layer, as in a stem plot, has no short strokes at its ends.
- The errors of x were drawn on the y axis without a word when the range had both `x` and `y`. That is now an error, `wrong_axis`, which says how to write it. It comes when another layer shows `y`, every `x` is between the ends and most of `y` isn't.

### Where points are common

A `contour` with `"stat": "density"` draws lines around the places where the points of two number columns are closest together, for each color and panel. Each line holds a share of the points: 25%, 50% and 75%, or the ones in `shares`, such as `[0.5, 0.95]`. The report counts the points that really are inside each line. See the recipe `clusters`.

- The spread of each point follows the correlation of the two columns, so the lines also fit narrow diagonal clouds. It is narrower when the points are in parts, such as separate clouds or a ring.
- The lines stop at zero when the whole column has no negative numbers, and at 100%.
- Each group needs 10 rows. Groups with fewer have no lines, and a warning names them.
- When many points are at the same place, a line can hold much more than its share. A warning says how much.
- A `trend` that leaves out groups with too few places now names them by color, `group` and panel. With `aes.group`, the warning had no name.

### Ellipses

`{"geom": "ellipse"}` draws an ellipse around the points of each color and panel. It is made so that another point of the same normal cloud is inside with a chance of 95%, or the ones in `shares`. With `"stat": "mean"` it is for the mean instead, with 95% confidence or the one in `confidence` (Hotelling's region). The report and a note always say which of the two it is. See the recipe `ellipses`.

- With few points, the ellipse is larger, because they don't tell exactly where the cloud is. Other tools often leave that out: with 8 points, their ellipse for 95% holds a new point in 82% or 91% of cases.
- A warning names the groups that clearly aren't like one normal cloud, such as two separate ones. Small groups can't tell: two clouds 6 standard deviations apart are mostly noticed from 100 rows on.
- Each group needs 5 rows that aren't all on one line. A warning names the others.
- On a log axis, it is the ellipse of the logs. Rows outside a `domain` still count.

### Arrows

`{"geom": "arrow"}` draws an arrow at each place, such as for wind or currents (a quiver plot). Two new channels, `u` and `v`, say how far it goes toward larger x and larger y. They are also flags, `--u` and `--v`. See the recipe `winds`.

- All arrows of a plot share one length scale. A reference arrow in the legend says how long a round number is, such as 10 m/s, and `labels.arrow` changes its title.
- On a reversed axis of numbers or dates, such as depth, arrows point the other way as well.
- `u` and `v` have to be in the same unit. The angle is theirs, and not a slope on the axes, which the report says.
- An arrow of zero is a dot. Axes make room for the tips, also past a `domain`.
- A warning comes when there are too many arrows to tell apart, or when many are too short to see beside one strong one, such as a code for a missing value.
- The report has the mean `u` and `v`, the mean strength and the strongest arrow of each color and panel.

### Square root and logit axes

Two new choices for the `type` of an axis.

- `sqrt` is for numbers such as counts, where a few are much larger than the rest. Most of its ticks are squares, such as 0, 25, 100 and 225, which are as far apart on the page. Negative numbers mirror the others. Stacked bars are an error, because the length of a part would depend on what is under it. Bins of whole numbers end at squares.
- `logit` is for shares between 0 and 1, such as a dose and its response. 1% and 99% are as far from 50%. Rows with exactly 0 or 1 have no place there, and the report counts them. Percent has to be divided by 100.0 in `query`. Numbers near 1 keep the digits that tell them apart, such as 99.987%.
- Trends, bins, densities, boxes and ellipses use the steps of the axis, and `slope_unit` says so.

### Zero on a log axis

A rule or band at 0 on a log axis made it go from 10⁻³²⁰ to 10³⁰⁰, with all points on one spot. Now a band from 0 reaches to the edge of the plot, and a rule, point or text at 0 is an error, because a log axis has no such place.

Ticks that the spec chooses for a log axis are written as 0.01, 1 and 100, and no longer as 0.01, 1.00 and 100.00. A density of percent on a symlog axis ends at 100%, and the note about its `bandwidth` says that it is on the symlog scale. On a log axis, the note about bins no longer suggests `bin_width`, which is an error there.

### Ticks that a format would round

With a `format` such as `{.0f}`, an axis with ticks at 0, 2.5, 5, 7.5 and 10 said 0, 3, 5, 8 and 10. Now an axis has fewer ticks when the format would write some as another number: 0, 5 and 10. If fewer than two are left, as from 0.2 to 0.8, the ticks get the digits that they need. So do ticks on a log axis, such as 0.01, 0.1 and 1, and ticks that the spec chooses, unless they are only rounded a little.

Ticks that the spec chooses also get enough decimals without a `format`. Before, 1000.01 and 1000.02 were both written as 1000.

### Color scales check their numbers

- `"scales": {"color": {"type": "log"}}` with a 0 in the data, or a `domain` from 0, made bplot use all the memory it could get. Negative numbers drew colors that meant nothing. Both are now errors that say which column or `domain` it is.
- A color `domain` with its ends swapped or equal, or with dates for a column of numbers, is an error, as it is for an axis. It was drawn wrong without a word.

### A smaller program

Built with Blood 0.0.30, the program is 8% smaller, and plots take 2% to 9% less memory. To build bplot from source, use that version.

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
