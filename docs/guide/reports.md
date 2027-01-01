<!-- Written by tools/update_guide.sh from bplot guide reports. Change cli/guide.blood instead. -->

## Reading a report

Run `bplot check plot.json --json` before rendering or `bplot draw plot.json -o plot.png --json`
to get the report with the image. Piping either command also selects JSON.

1. Compare `rows.read` with `rows.drawn`. For example, 342 of 344 penguins have both flipper length
   and body mass. Look at `rows.dropped` for the columns and reasons before describing the sample.
2. Check `guesses` and `scales`. If a numeric code became a measurement, set its type in `fields`,
   for example `"fields": {"store": "category"}`. Use `bplot check plot.json --resolved` to inspect defaults.
   Both `check --resolved` and `draw --spec` print paths for the current directory. Use `--save-spec`
   to write paths relative to another folder. Text attached to line ends keeps its implicit settings.
3. Check `layers` for the statistics used. A bar summing many rows is one mark, not one row.
   `values` and `ranges` have the numbers behind bars, lines, tiles, means and up to 30 points, so quote those
   instead of reading them off the image. More points than that are summed up in `clouds`, one for each color, shape
   and panel: the lowest, median and highest `x` and `y`, and the correlation `r`. Beside names, `spreads` has their
   quartiles per panel, color and shape instead. `regions` has the lines around points, with how many are inside each. `ellipses` has the middle and the ends of each ellipse, and whether it is `of` the points or the mean. For long lines, they hold the first, lowest, highest and last value, and `more` counts the others.
   `comparisons` has the computed p-values behind brackets. JSON statistics keep the computed
   precision, so values may have more digits than in earlier reports. Display labels still round.
   `rows` is how many rows a mean or median stands for.
   `same_values_as` is the position in `layers` of the layer that lists the same numbers.
4. Review `warnings` for potential problems and `notes` for context. Each has a stable `code`, a message,
   and optionally a location (`at`) and advice (`suggest`). Check the result again after making an edit.
   For example, `few_rows` becomes a note when a matching point layer already shows the observations.
   For `hidden_words`, try `bplot edit plot.json size=wide -w`
   and redraw. `covering_note` names a free place for a note that covers points or lines.
   Inspect the image too: a successful command can still leave labels out.

Exit status 0 means success, 1 means a data, spec or file problem, and 2 means incorrect CLI usage.
All of them are JSON when piped. When drawing from flags, `at` names the flag, such as `--bins`.
For a failed check, read each error's `message`, plus `at` and `suggest` when present. Fix the spec
and check again: column errors may only appear after the spec itself is valid.
