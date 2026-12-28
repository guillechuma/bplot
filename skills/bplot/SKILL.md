---
name: bplot
description: Recommend and draw plots and charts (scatter, bubble, line, bar, histogram, boxplot, violin, density, trend line, heatmap, 2D histogram, error bars and confidence intervals, p-value brackets between groups, forest plot, schedule or Gantt chart, small multiples, figures of several plots), light or dark, as PNG, SVG, PDF or a web page with tooltips from a CSV, TSV, JSON, Parquet or Arrow (Feather) file (also .gz) with the bplot command. Use when asked to plot, chart, graph or visualize data in a file, or to make a figure for a report, paper, journal or slide.
---

# bplot

1. Start with `bplot guide quick`. Use `bplot guide charts` to choose a geometry, `stats` for aggregation or intervals, `style` for labels and scales, `themes` for backgrounds and color palettes, and `sql` for joins.
2. Run `bplot describe FILE` before writing a spec, so column names and meanings are known, not guessed.
   When choosing a chart, run `bplot suggest FILE --x COLUMN [--y COLUMN] --json`. Check the inferred roles and complete row count. Compare `recommended` with `alternatives` against the user's question. Use choice IDs and warning codes for decisions. Only connect known subjects with `--group`. If `missing_group` occurs, leave observations unconnected unless the user has supplied IDs or requested a filtered population. Every choice must draw the reported `complete` count. Pass the selected `spec` as JSON to `bplot check -` from the same directory. To save the top choice elsewhere, use `--save-spec plot.json`. See `bplot guide quick` for overrides and the response format.
3. Draw with `bplot draw plot.json -o plot.png`. When starting from flags, add `--save-spec plot.json` for a chart the user can revise. For a paper, set `"size": "85mm"` and write a `.pdf`, or a `.png` with `--dpi 600` if the journal asks for that. For someone who will open it in a browser, also write a `.html`, which shows numbers under the pointer. For several plots on one page, write one spec with `plots`, as `bplot guide figures` shows, instead of joining images.
4. When a title, subtitle or caption quotes a number from the data, don't type it. Let `facts` fill it in, as `bplot guide sql` shows.
5. Inspect the image and compare rows read with rows drawn. Read warnings and notes; fix or explain omissions that affect the result. See `bplot guide reports` to interpret them.

When a person wants a quick look in their own terminal, tell them the `bplot show` command to run, with the same flags or spec. It needs a terminal, so it doesn't work in an agent's own commands.

`bplot guide recipes` has complete specs to adapt, and `bplot guide keys` lists every key.
