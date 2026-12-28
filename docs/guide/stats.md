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
  (95% confidence), `intercept` and `r2`. When all the y values are the same, `r2` is undefined and left out.
  A smooth trend is loess, fitted around each place to the nearest 75%
  of the points, and the report lists five places on it.
  On a log axis the line is straight on the page. For one trend over all colors, give
  it a constant color: `{"geom": "trend", "set": {"color": "ink"}}`.
- **Ranges** without `low` and `high` show a 95% confidence interval for the mean. For a
  group containing only zeros and ones they estimate the share. Each entry in `ranges` records its
  `method`, either `wilson` for a share or `student_t` for a mean. They say how sure the mean is, not how spread the rows are, so say
  what they are in a caption. The report's `ranges` has the numbers. With `color`, ranges and the points or bars
  they belong to go side by side.
- **Brackets** compare the rows of two groups with Welch's t-test, or `"stat": "mann_whitney"` for values with
  extreme ones or only an order. All pairs are compared for up to 4 groups, otherwise choose with `pairs`. When
  colors go side by side, they are compared at each name. The p-values are corrected with Holm's method for every
  comparison in the layer, so ask only for those you need. Say the test in a caption. The report's `comparisons`
  has the numbers, with `alone` for p before the correction. `"set": {"stars": true}` shows stars instead.
  Rows have to be separate subjects. The warning `paired_rows` says when a column such as `patient` has the same
  values in both groups. It can't see columns that `query` leaves out. For repeated measurements or any other
  test, supply your own result through `set.label` with `pairs`, in one layer for each result.
- **Durations** such as `5:30` or `1:06:28` are read as they are, and `set`, `domain` and `ticks` take them too.
  For seconds, for example from a `query`, use `"fields": {"time": "duration"}`. `bin_width` and the
  numbers in the report are in seconds.
- **Tiles** count rows unless `color` has a number column. With several rows for a tile, set `stat`.
  A tile without rows stays empty. On numbers and dates, evenly spaced values get a tile each. Others are
  cut into round bins when tiles count or average. `"bins": 40` allows up to 40 along each axis.
- **Points beside names** are spread out a little so they don't cover each other, unless the plot has a
  `line`. `"position": "identity"` keeps them in line.
