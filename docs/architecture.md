# How bplot draws a chart

The [Blood library](../lib/package.blood) declares no system capabilities. Give it a table and a spec and
it returns a scene, the resolved spec and a report. The [CLI](../cli/main.blood) reads the files, runs
optional SQL and writes the result. The [viewer](viewer.md) is a separate application.

## From measurements to marks

Run these commands from the repository root.

```sh
bplot suggest examples/penguins.csv --x species --y body_mass_g --save-spec mass.json
bplot check mass.json
bplot draw mass.json -o mass.png
```

![Penguin body mass by species with individual observations over boxes](penguin-mass.png)

1. [Read the table](../lib/table.blood). For a CSV, bplot stores bytes and compact field locations.
   For a histogram, counts, sums, means or a straight trend, a [reducer](../lib/reduce.blood) goes through a large CSV in pieces
   instead, and [another](../lib/reduce_tiles.blood) for tiles and hexagons. It keeps a row for each mark, or for each pair of cells of a tile, with the count and sum of its rows, and the steps below don't change.
   The plots of a [figure](../cli/figure.blood) that use one file share that pass.
   [Another thread](../cli/pieces.blood) unpacks a file that is compressed with gzip meanwhile. A large Parquet file goes to the
   reducers [one group of rows at a time](../lib/parquet_groups.blood).
   For any other plot of a large CSV without a query or facts, a [keeper](../lib/keep.blood) keeps only the cells of columns that
   the spec names. The readers of Parquet and Arrow files do the same for files of any size. The cells are freed once the columns are read as numbers.
   With a query, [the CLI](../cli/query.blood) runs SQL first. Typed file readers produce the same table interface.
2. [Bind the spec](../lib/bind.blood). The x channel refers to a categorical column and y to a number.
   [Column inference](../lib/column.blood) uses the name and values. Field overrides take precedence.
   The [plot builder](../lib/plot.blood) identifies usable rows for each layer. Two of 344 records have no mass.
3. [Build marks](../lib/marks.blood). The [box layer](../lib/spread.blood) sorts the values in each species
   and interpolates quartiles. The Adelie box spans 3,350 to 4,000 g with a median of 3,700 g.
   The point layer shows all 342 measurements. Jitter moves points along the category axis.
4. [Lay out panels](../lib/layout.blood). Labels, legends and axes take space before marks are
   [projected](../lib/draw.blood) onto a [scene](../lib/scene.blood) of positioned shapes and text.
   The [report](../lib/reporting.blood) combines computed values with layout observations such as overlapping points.
   It [warns](../lib/warnings.blood) about what may be wrong, and notes what bplot [chose](../lib/choices.blood).
5. [Write a file](../cli/main.blood). [PNG](../lib/png_out.blood) rasterizes the shapes with Blood's SVG
   utilities, bundled glyph outlines and image encoder. [SVG](../lib/svg_out.blood) writes editable elements.
   [PDF](../lib/pdf_out.blood) embeds fonts. [HTML](../lib/html_out.blood) wraps SVG with hover information.
   Dense groups of marks may become raster images in vector files. Read the `drawn_as_picture` note.

## Calling the library

A caller that already holds a `bplot.Table` can ask for suggestions without a shell or filesystem.
This function uses the same rules as the CLI.

```blood
pub fn by_species(table: bplot.Table) -> bplot.Suggestions fails { bplot.Problems } {
    let source = bplot.Spec.new("examples/penguins.csv")
    let columns = bplot.Selection { x: "species", y: .Some("body_mass_g") }
    bplot.suggest(table, source, columns)?
}
```

The source supplies the data reference and query to put in each new spec. Pass a table containing the query
result if there is a query. The caller handles SQL. Supply optional `x_type`, `y_type`, `x_levels` or `group`
on `Selection`. Additional source warnings may be passed as a fourth argument. The table remains available
to the caller. To consume it in a drawing, use `bplot.draw(result.recommended.spec, move table)?`.

[Profiles](../lib/profile.blood) use a shared set of complete rows for the selected columns. A
`Role` groups related column meanings for the [recommendation rules](../lib/suggest.blood).
Choices are deterministic heuristics. For example, violin plots require at least 20 measurements and
more than one distinct value in every group. A scatter with at least 2,000 pairs, frequent duplicates,
or substantial measured overlap can yield count tiles. These choices do not establish statistical significance.

Each candidate is serialized, parsed, bound against the borrowed table and laid out. Choices whose row count
differs from the profile are excluded. This catches changes of denominator when moving a field from an axis
to color. If no candidate remains, bplot reports a failure. The [response schema](../lib/schema.blood)
shares its chart definitions with `bplot schema`. Run `bplot schema --suggest` to read it.

For agents, use choice IDs and reason codes for control flow. New codes may appear. Fall back to the
profiles and human reason for unknown codes. The [quick guide](guide/quick.md#choosing-a-chart) shows how
to select and render an alternative. The [reports guide](guide/reports.md) covers dropped rows and warnings.
