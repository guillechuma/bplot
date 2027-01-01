<!-- Written by tools/update_guide.sh from bplot guide style. Change cli/guide.blood instead. -->

## Labels, scales and colors

- **Titles** of the axes and legends are in `labels`: `x`, `y`, `color`, `size` and `shape`. An empty one is left out.
- **Order of names:** first appearance, which also decides their colors, even when they are sorted. `"scales": {"y": {"sort": "descending"}}` puts the largest
  first. For a fixed order, use `"fields": {"size": {"type": "ordered", "levels": ["S", "M", "L"]}}`.
  On `y`, the first name is at the top.
- **Shapes** of names: `"scales": {"shape": {"values": {"control": "circle", "treated": "triangle"}}}`, with the column as
  `shape` in `aes`. Names left out get the shapes that are left, in this order: circle, triangle, square, cross, diamond, plus.
- **Meanings** are guessed from names and values, and listed under `guesses`. Correct them in `fields`:
  `{"store": "category", "load": "fraction"}`. Codes such as the zip code `01234` keep their zero. `fraction` shows 0.15 as 15%. `delta` centers colors on zero. `rank` puts 1 at the top.
  A date column marked `month` or `weekday` is grouped by it, with all years together.
- **Units** use `unit` for input and `display_unit` for conversion. See `bplot guide units`.
- **Number formats:** `{"euros": {"format": "€{,.0f}"}}` writes `€20,000` on axes, marks and legends. The number goes in
  the braces, as in Python: `{,}` adds commas, `{.2f}` keeps two decimals, `{.0%}` shows 0.15 as 15%, `{.1s}` shows
  1500000 as 1.5M, `{.1e}` as 1.5×10⁶, and `{+.1f}` adds plus signs. Without one, numbers get the decimals they need.
  On an axis, `{e}` writes 10⁻³, 10⁻² and so on if all ticks are powers of ten. If the format would round
  the ticks, an axis has fewer of them, or writes more digits.
- **Print:** `"size": "85mm"` is a width on paper with a height that fits, and `["85mm", "60mm"]` sets both. `cm` and
  `in` work too. Axis text is then 7 points and titles are larger, so don't shrink the figure afterwards. The figure fills
  the page, so for a page with margins, subtract them. Write it as `.pdf`, or as `.png` with 300 pixels per inch.
  If a journal wants more, use `bplot draw plot.json -o plot.png --dpi 600`.
  More than 5,000 marks become one picture inside a PDF, with the axes and text still sharp and editable.
  `"theme": "print"` suits most journals.
- **Dates** in a spec are written year first: `2024-03-01`, `2024-03` or `2024-03-01T14:30`. Files can also
  have `25/12/2024`, and semicolons with decimal commas. `describe` says how it read them, and a `query`
  gets the dates year first and the numbers with points.
- **Titles**, subtitles and captions go on up to three lines. Write `\n` to choose where a line ends:
  `"title": "Sales doubled\nin the north"`. Other words stay on one line. Margins and ticks are
  handled for you. Leave out `size` unless asked.
  A PNG has twice as many pixels as `size`, so that it looks sharp. `--dpi 96` gives exactly `size`, and a higher
  number more pixels with the same layout. It belongs to `draw`, so a spec doesn't keep it. For labels at chosen places, use `"scales": {"x": {"ticks": [0, 2, 4, 8, 12]}}`. An empty title, `"x": ""`, leaves no space.
- bplot plots tidy data: one row for each thing, one column for each kind of value. Join, filter and
  reshape with your own tools or with `query`.
