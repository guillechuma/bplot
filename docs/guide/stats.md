<!-- Written by tools/update_guide.sh from bplot guide stats. Change cli/guide.blood instead. -->

## Calculations and grouping

- **Several rows for one bar** is an error. Say how to combine them: `"stat": "sum"`, `mean` or
  `median`. The same stats work for `line`, `point` and `text`.
- **Colors split bars and lines.** Use `group` to split lines without coloring them. A layer that
  sets a constant color ignores `aes.color`, so it isn't split.
- **Bars** stack by default. `"position": "dodge"` puts them side by side. They always start at zero.
- **Words** go past the end of a bar, or above a point. `aes.label` changes the words, not the place.
  Rows with an empty label get none. Labels that are the same along a whole line go to its end. A missing value leaves a gap in a line. To choose the place, set `side` to `above`, `below`, `left`, `right` or `center`.
- **Two sides**, as in a population pyramid: make one side negative in `query`, and add
  `"scales": {"x": {"signs": false}}` to hide the minus signs.
- **Histograms** put a value on an edge in the bin that starts there: 175 is in `175 – 180`, not in `170 – 175`. Only
  the last of a number of `bins` also holds the largest value. `bins` sets how many there are, and `bin_width` how wide.
- **Boxes** hold the middle half of the values, with a line at the median. A quarter that lies between two values goes
  straight from one to the other, as in R and NumPy, and other tools may differ a little. The whiskers reach the last value
  within 1.5 box lengths, and dots are values beyond. Say so in a caption if readers may not know. The
  report's `low` and `high` are the ends of the whiskers, and `all` has the smallest and largest value.
  For small groups, add a `point` layer to show observations alongside the box. A `box` after a `density` fits inside the violin.
  When `point` shows every row over a `box`, the box draws no dots of its own, and
  `{"geom": "dash", "stat": "median"}` on top keeps the median visible.
- **Densities** leave out the numbers on their own axis, because only the shape matters. After a
  `histogram`, the curve has the height of the bars. `bandwidth` makes it smoother or more detailed, and
  without it Silverman's rule decides, as in R. The ends reach a little past the smallest and largest value. Without a
  histogram, every curve or violin has the same area, so its size doesn't say how many rows a group has.
- **Trends** are fitted separately for each color. The report's `fits` has the slope, `slope_range`
  (95% confidence by default), `intercept` and `r2`. When all the y values are the same, `r2` is undefined and left out.
  A smooth trend is loess, fitted around each place to the nearest 75%
  of the points, and the report lists five places on it.
  On a log axis the line is straight on the page. For one trend over all colors, give
  it a constant color: `{"geom": "trend", "set": {"color": "ink"}}`.
- **Empirical cumulative distributions** use `"geom":"ecdf"` with x. Ties share the fraction at or below x per panel and group.
- **Normal QQ plots** use `"geom":"qq"` with y. The horizontal axis uses standard normal quantiles at (rank − 0.5) / n.
- **Ridgelines** use `"geom":"ridgeline"` with numeric x and categorical y. Each density has a flat baseline and shares the same height scale.
- **Panel aspect** is width divided by height. Set `"aspect":1` on a plot for square panels. The page size stays fixed.
- **Other axes of numbers** need a `type` in `scales`. Besides `log`, there is `sqrt`, where negative numbers mirror the others,
  and `symlog`, which is linear from −1 to 1 and then adds one unit of distance for each decade. `logit` is for shares between 0 and 1,
  such as a dose and its response: 1% and 99% are as far from 50%. Work out the shares in `query`, such as `avg(alive) AS share`
  or `pct / 100.0 AS share`. Rows with exactly 0 or 1 have no place there, and the report counts them. Fits, bins and densities use the steps
  of the axis (see the recipe `dose-response`), and `slope_unit` names them: log10 for `log`, and the natural logarithm of share / (1 − share) for `logit`.
- **Hexagonal bins** use `"geom":"hexbin"` on numeric x and y. Choose grid resolution with `bins`. Cells count rows or summarize a color column with mean, median or sum.
- **Contours** use `"geom":"contour"` with x and y grid coordinates and numeric color for height. Set `bands` (default 8) and `"filled":true` for shaded bands. Missing grid corners leave holes.
- **Density of pairs** uses `"geom":"contour"` with `"stat":"density"` on numeric x and y, with one set of lines for each color and panel. Each line holds a share of the points, where they are closest together. Choose them with `"shares":[0.5,0.95]`. Left out, they hold 25%, 50% and 75%. Name them in the caption. Each group needs 10 rows. Rows outside a `domain` don't count. The report has `regions`, with how many points are inside each line, and `bandwidth`, how far each point was spread along x and y: in the column's units, days for dates, and steps of the axis on `log`, `symlog`, `sqrt` and `logit` axes. It is chosen from the data, and smaller when they are in separate clouds. `tilt` is the correlation of that spread.
- **Ellipses** use `"geom":"ellipse"` on numeric x and y, one for each color and panel. Without a `stat` they are for the points: a new point
  of the same normal cloud is inside with a chance of 95%, or the ones in `"shares":[0.5,0.95]`. With `"stat":"mean"` they are for the mean,
  with 95% confidence or the one in `confidence`, and much smaller. Say in the caption which one it is. The report's `ellipses` says it in `of`.
  Each group needs 5 rows. Rows outside a `domain` count. A warning names groups that clearly aren't like one normal cloud: use a density of pairs for those.
  Fewer than about 50 rows often can't tell, so look at the points. In small skewed groups, the ellipse for the mean holds it less often than it says.
- **Arrows** use `"geom":"arrow"` with x, y, `u` and `v`: how far each goes toward larger x and larger y, in the same unit.
  They start at their place, and point the other way when an axis of numbers or dates is reversed. Axes make room for the tips, also past a `domain`. All share one length scale, and a reference arrow in the legend says how long a unit is:
  set the unit in `fields` and its title in `labels.arrow`. The angle is that of `u` and `v`, not a slope on the axes. Zero is a dot.
  From a speed and the direction that wind comes from, in degrees: `"query":"SELECT *, -speed * sin(radians(degrees_from)) AS u, -speed * cos(radians(degrees_from)) AS v FROM data"`.
  Hundreds of arrows are readable, and thousands aren't: show the means of larger squares. The report's `arrows` has the mean `u` and `v`, the mean `strength` and the strongest arrow of each color and panel.
- **Step lines** use `"geom":"step"` to hold each value until the next x.
- **Paired tests** use `"paired_by":"subject_id"` on a bracket. Each subject must occur once per group. The paired t-test uses within-subject differences.
- **Effects** follow pair order. Welch reports `mean_difference` (first minus second), Mann–Whitney reports `rank_biserial` from −1 to 1.
- **Missing data** on a layer accepts `"missing":"error"` to refuse incomplete rows or `"drop"` to remove them. Identity lines default to `"gap"` for missing y.
- **Weights** use `"weight":"w"` on sum, mean, median and mean range layers. Negative weights fail, missing and zero weights drop. Ranges approximate a t interval using reliability weights and Kish effective sample size.
- **Bootstrap** mean ranges with `"bootstrap":2000`. Independent draws with replacement, fixed seed 1729, percentile endpoints. Use 100–100000 resamples and at most 100 million draws per group.
- **Confidence** on a mean range or trend defaults to 0.95. Set `"confidence":0.9` on the layer for two-sided 90% intervals.
- **Ranges** without `low` and `high` default to a 95% confidence interval for the mean. For a
  group containing only zeros and ones they estimate the share. Each entry in `ranges` records its
  `method`, one of `wilson`, `student_t`, `bootstrap` or `weighted_t`. They say how sure the mean is, not how spread the rows are, so say
  what they are in a caption. The report's `ranges` has the numbers. With `color`, ranges and the points or bars
  they belong to go side by side.
- **Brackets** compare the rows of two groups with Welch's t-test, or `"stat": "mann_whitney"` for values with
  extreme ones or only an order. All pairs are compared for up to 4 groups, otherwise choose with `pairs`. When
  colors go side by side, they are compared at each name. The p-values are corrected with Holm's method for every
  comparison in the layer, so ask only for those you need. Say the test in a caption. The report's `comparisons`
  has the numbers, with `alone` for p before the correction. `"set": {"stars": true}` shows stars instead.
  Welch and Mann–Whitney assume independent groups. For repeated measurements, use `paired_by`
  with one row per subject per group. The `paired_rows` warning helps detect unintentional pairing
  in columns retained by the query. To show a result computed elsewhere, use `set.label` with `pairs`.
- **Durations** such as `5:30` or `1:06:28` are read as they are, and `set`, `domain` and `ticks` take them too.
  For seconds, for example from a `query`, use `"fields": {"time": "duration"}`. `bin_width` and the
  numbers in the report are in seconds.
- **Tiles** count rows unless `color` has a number column. With several rows for a tile, set `stat`.
  A tile without rows stays empty. On numbers and dates, evenly spaced values get a tile each. Others are
  cut into round bins when tiles count or average. `"bins": 40` allows up to 40 along each axis.
- **Points beside names** are spread out a little so they don't cover each other, unless the plot has a
  `line`. `"position": "identity"` keeps them in line.
