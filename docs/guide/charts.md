<!-- Written by tools/update_guide.sh from bplot guide charts. Change cli/guide.blood instead. -->

## Choosing a geom

| To show | Use |
|---|---|
| Changes that hold until the next observation | `step` with x and y |
| Cumulative probability | `ecdf` with x and optional color |
| Normal quantiles against observations | `qq` with y |
| Densities stacked by category | `ridgeline` with numeric x and categorical y |
| Dense clouds of points | `hexbin` with x, y and optional numeric color |
| Where points of two numbers are common | `contour` with x, y and `"stat": "density"`, after `point`. Each line holds a share of the points. See the recipe `clusters` |
| The spread of each group, or how sure its mean is, on two numbers | `ellipse` after `point`: for 95% of the points, or with `"stat": "mean"` for the mean. See the recipe `ellipses` |
| Direction and strength at places, such as wind or currents | `arrow` with x, y, `u` and `v`. See the recipe `winds` |
| Interpolated levels on a grid | `contour` with x, y and numeric color. Set `filled` for bands |
| How two numbers relate | `point` |
| The trend in points | `trend` after `point`. It is straight, or bends with `"stat": "smooth"`. Both default to a 95% band |
| Change over time or in order | `line` |
| The name of each line at its end, instead of a legend | `text` after `line`, with nothing else. With a `stat`, it writes values instead |
| The name of each `ellipse`, or of each group in a density `contour` | `text` after it, with nothing else. Each name goes beside its outline |
| An amount for each name | `bar`, with long names on `y` |
| How many rows each name has | `bar` with only `x` or only `y` |
| Parts of a whole | `bar` with `color` and `"position": "fill"` |
| How one number is spread | `histogram` with only `x` |
| The same as a smooth curve, also for a few groups at once | `density` with only `x`, and `color` |
| How a number is spread for each name | `box`, or `density` for violins, with the names on `x` or `y` |
| A number for each name, every row | `point` with the names on `x` or `y` |
| The median or mean of each name, over its rows | `dash` after `point`, with `"stat": "median"` |
| How sure a mean or a share is (error bars) | `range` after `bar`, or before `point`, with `"stat": "mean"` in the other layer |
| Whether two groups differ (p-values, significance stars) | `bracket` after `box`, `point` or `bar`. `"pairs": [["Control", "Drug A"]]` chooses which groups |
| A range you already have, or a schedule | `range` with `aes.low` and `aes.high`, and names or `x` for its place |
| Studies with their intervals (a forest plot) | the same with `y` for the names, then `point` with `aes.x`, and a `rule` at no effect |
| The same around a line, as a shaded area | `range` before `line` |
| The area under a line | the same, with `low` from a column of zeros: `SELECT day, total, 0 AS zero FROM data` |
| Errors of both x and y | two `range` layers and a `point`, each with its own `aes`. See the recipe `both-errors` |
| A line from zero to each value (stems, lollipops) | `range` from a column of zeros, then `point`. See the recipe `stems` |
| Changes against p-values (a volcano plot) | `point` with the p-values on a log `y` with `"reverse": true`. See the recipe `volcano` |
| Whether two methods agree (a Bland–Altman plot) | their difference against their mean, with the limits as a `range`. See the recipe `agreement` |
| A period or a stretch of an axis | `band` with `"set": {"x": ["2024-03-01", "2024-03-08"], "label": "Sale"}` |
| A target, a limit or an event | `rule` with `"set": {"y": 100, "label": "Target"}`, or a date such as `"x": "2025-09-15"`. `"dashed": true` works too |
| Groups of points that stay apart in gray print, or for color-blind readers | `point` with the same column as `color` and `shape`. There are 6 shapes |
| Two groupings of the same points | `point` with one as `color` and the other as `shape` |
| A plan or a forecast beside real numbers | `line`, with `"scales": {"color": {"dashed": ["Plan"]}}` |
| A forecast that continues a line | a second `line` with `"set": {"dashed": true}` and a column that is empty before it. See the recipe `forecast` |
| Values on bars or tiles, or the medians of boxes | `text` after them, with nothing else |
| Totals of stacked bars | `text` after `bar`, with `"stat": "sum", "set": {"color": "ink"}` |
| Names on points | `text` after `point`, with `aes.label` |
| A note | `text` with `"set": {"x": 5, "y": 20, "label": "Sale starts"}` |
| A note in one of many panels | the same with `"panel": "Oslo"`, the name above the panel. Without it, the note is in the first one |
| A number for each pair of names, dates or steps (a heatmap) | `tile`, with the number as `color` |
| Where thousands of points are | `tile` with only `x` and `y`, which counts the rows in each place |
| Many groups at once | `facet`. All panels share the same axes, so that they can be compared |
| Panels in different units, or of very different sizes | `facet` with `"scales": "free_y"`, or `free_x` or `free`. Say in a subtitle that the scales differ |
