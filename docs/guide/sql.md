<!-- Written by tools/update_guide.sh from bplot guide sql. Change cli/guide.blood instead. -->

## Joins and filters with `query`

`query` is one SQLite `SELECT`. `aes` and `fields` then use the columns it returns. A single file is
the table `data`. To use several, name them:

    {"data": {"visits": "visits.csv", "cities": "cities.csv"},
     "query": "SELECT v.day, c.country, v.visits FROM visits v JOIN cities c ON c.city = v.city",
     "aes": {"x": "day", "y": "visits", "color": "country"},
     "layers": [{"geom": "line"}]}

- `bplot describe plot.json` lists what the query returns. For one file, so does
  `bplot describe data.csv --query "SELECT ..."`. `--rows 10` shows the first rows as well.
- The report's `tables` has the rows in each file, and `rows.read` has the rows returned. Compare them
  to notice a join that lost or repeated rows.
- Empty cells and words such as `NA` are `NULL`. Dates are text, so `strftime('%Y-%m', day)` works.
  Compare them with text that is written the same way: `2024-03-01 14:00` and `2024-03-01T14:00` differ.
- A column with a few words among its numbers, such as `<5`, is text in SQL, so `max` and `ORDER BY` put 9 above 10.
  Both `describe` and the chart report warn with `text_in_numbers`. Leave those rows out with `WHERE`, and use `CAST(x AS REAL)`.
- Dividing whole numbers drops the rest: `7/2` is 3. Write `7.0/2` or `1.0 * a / b`.
- To turn columns into rows, stack them: `SELECT gene, 'before' AS stage, before AS level FROM data
  UNION ALL SELECT gene, 'after', after FROM data`.
- To sort by something else, end with `ORDER BY`: names keep the order they come in.
- Days between dates are `julianday(b) - julianday(a)`.
- For one value per month of each year, use `strftime('%Y-%m', day)`. For the hour, `strftime('%H', time)`.
- For a sample of a large file, end with `ORDER BY random() LIMIT 500`. It is the same sample each time.
- Name worked-out columns with `AS`. Put names with spaces, or that are SQL words, in double quotes.
- `printf('%.1f', x)`, `sqrt(x)` and window functions work, such as `sum(n) OVER (ORDER BY day)` for a running total.
- Leave plain sums, means and counts to `stat`. It knows about colors and stacking.
- `corr(x, y)` is Pearson's correlation of the rows with both values. It takes no `DISTINCT`, `FILTER` or `OVER`.
- There is no `stddev`, `median` or `quantile`. The report has medians and quartiles.
- Not supported: `RIGHT`, `FULL` and `NATURAL` joins, `WITH RECURSIVE`, `REGEXP`, and a `JOIN` inside a subquery
  that uses the outer row. Work that part out in a `WITH` first.

## Numbers in titles with `facts`

Don't type numbers from the data into a title, subtitle or caption. Give each a name and a `SELECT` that returns one row:

    {"data": "sales.csv",
     "query": "SELECT product, sum(revenue) AS revenue FROM data GROUP BY 1",
     "facts": {"rows": "SELECT count(*) FROM data",
               "best": "SELECT product, revenue FROM plotted ORDER BY revenue DESC LIMIT 1"},
     "labels": {"title": "{best.product} earned the most: €{best.revenue:,.0f}K", "caption": "{rows} sales"},
     "aes": {"x": "revenue", "y": "product"}, "layers": [{"geom": "bar"}]}

- The tables are the same as for `query`. `plotted` has the rows that `query` returns, so it needs a `query`.
- One column is `{rows}`. With several, name them: `{best.product}`.
- After a colon comes a number format, as in Python: `{x:,.0f}`, `{x:.1f}`, `{x:+.1f}`, `{x:.0%}` for 0.15 as 15%, `{x:.1e}` for 1.5×10⁶.
  Without one, whole numbers have no commas and others get about three digits. Text stays as it is.
- The report has the finished `labels`, and the `facts` before rounding. Read both.
- In a spec with `facts`, write `{{` and `}}` for braces.
- Facts don't go in axis titles or in the `label` of a layer.
