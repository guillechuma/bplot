# bplot quality plan

The baseline is 0.3.0 at `b0fbe01`. The checks below protect the fixes in the working tree. See [Contributing](../CONTRIBUTING.md) for the commands and the release checklist.

## Release blockers

### 1. Reproduce resolved specs

Previously, 40 of 46 resolved recipes reproduced the original SVG. Five changed their labels and `dark` failed because its text layer inherited a smooth trend's stat. The bound layer still uses that stat to draw. When exporting the reusable spec, [finished](../lib/plot.blood) leaves stat and position implicit for line-end labels. Explicitly requesting smooth on a text layer remains an error.

The [Blood gallery test](../cli/examples_tests.blood) checks scenes and report contents. The [CLI tests](../tools/test_contract.py) run in a separate directory and require byte-identical SVGs and PNGs plus the journal PDF. They compare warnings, rows and layer statistics recursively. Inferred types become explicit in a resolved spec, so the list of guesses can change. Every gallery recipe is also validated against the spec schema before and after resolution.

The [history fixture](../cli/fixtures/history.json) provides a second check. Both passes must draw 243 records with three endpoint labels and no hidden words. Previously the second pass tried 243 labels and dropped 157.

### 2. Preserve statistical precision

Reports keep the computed floating-point values for observations, intervals, quartiles, fits, correlations and comparisons. Clients comparing serialized numbers may see additional digits. Labels keep their display formatting. The CLI suite uses offsets and changes of scale, and checks fits and correlations against Python's statistics module. For the values 1000000.1, 1000000.2 and 1000000.3 the mean is about 1000000.2 and the Student interval width is about 0.4968. Previously the JSON reported zero width.

### 3. Carry SQL warnings through describe

For values 9, 10 and the text `<5`, SQLite averages all three as 6.33 because the text contributes zero. Tests require `text_in_numbers` in describe, suggest and draw, check the terminal explanation and include a clean numeric control. The caller decides how to handle censored observations.

### 4. Preserve data references

The CLI exports data and theme references from the source spec's directory into the calling context. Saved specs use their destination folder. Tests include same-named files, symlinks, spaces, absolute paths, stdin, named SQL sources, panel-specific data and missing output directories. Both of these pipelines must succeed from the repository root.

```sh
bplot draw examples/lines.json --spec | bplot check -
bplot check examples/figure.json --resolved | bplot check -
```

## CLI and performance checks

- Command help, structured usage errors, character output in pipes and per-panel row counts have subprocess coverage. Figures count observations across panels, so three views of 342 records yield 1,026 observations.
- JSON classification passes its original bytes to the chosen reader. A regression test changes the file between classification and use. Panels can borrow a shared query result using the optional `by_plot` index in `draw_figure`. Panels with their own facts remain separate.
- [The benchmark](../tools/bench_loading.py) compares reports and SVGs before reporting median elapsed time and peak resident memory. On an Apple M1 with Blood 0.0.26, three runs of the 100,000-row, 18-column case with eight panels reduced peak memory from 185.5 to 66.7 MiB. Narrow two-column results changed little. Timings are diagnostic and do not gate CI.
- [The Chrome test](../tools/test_html.py) checks focus, keyboard navigation, pointer tooltips and dismissal on a local HTML export. The viewer has a separate test suite for file changes, recovery and sizing.

## Before publishing

Pull requests run the Blood and optimized CLI checks with read-only repository permissions. Release jobs exercise the CLI contracts on each build target. Require installer smoke tests on macOS arm64, Linux arm64 and Linux x86-64. Verify the live viewer visibly reloads an edited spec, inspect a print-size PDF, and confirm the hosted workflows passed for the release commit.
