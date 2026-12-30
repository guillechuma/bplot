<!-- Written by tools/update_guide.sh from bplot guide units. Change cli/guide.blood instead. -->

# Measurement units

For a file with numeric milliseconds, try

```sh
bplot draw runs.csv --x run --y latency_ms --y-display-unit s -o runs.svg
```

Use `--y-unit ms` to declare the source when the name doesn't say it. The same
flags work with x and with `show`. In a spec, put units on the column in `fields`.

```json
{"data":"runs.csv","aes":{"x":"run","y":"latency_ms"},
 "fields":{"latency_ms":{"unit":"ms","display_unit":"s"}},
 "layers":[{"geom":"point"}]}
```

- `unit` describes bare input numbers. With no declaration, bplot looks for a
  case-sensitive suffix like `_mL`, `_kWh`, `_mg_L`, `_km_h` or `temp_C`.
  Names like `visits_per_day`, `group_B` or `energy_J` get none, so declare it if they have one.
  It also reads separated values such as `250 ms` and `0.5 s` in one column.
  Without a header unit, the first recognized reading sets the source.
  Declare a source for compact readings like `250ms`.
- `display_unit` converts values after SQL and before statistics, scales and
  hints. Specify limits, ticks, bin widths and reference lines in display units.
  A custom title replaces the generated title, so include the unit yourself.
- Compatible measurements sharing an axis use the first unit unless you
  choose a display unit. Conflicting targets and incompatible units fail.
  Columns with no known source stay unchanged. Set their source explicitly.
- Set `"secondary_unit":"°F"` in `scales.y` to repeat Celsius ticks on the right in Fahrenheit. The equivalent x axis appears above the plot. Requires shared numeric scales.
- `auto` chooses one display unit from the largest absolute reading for
  time, length, mass, liquid volume, frequency, bytes or sequence length.
  Other dimensions keep their source. `check --resolved` freezes the choice.
- Use `number` for absolute temperatures and `delta` for differences.
  Converting 10 °C to °F gives 50 for a temperature or 18 for a change.
  Clock durations have their own seconds-based formatting. For numeric
  elapsed time with unit conversion use `number`.

Symbols include m, g, L, s, Hz, mol, Pa, W, J, Wh, B, bp and reads with
metric prefixes, KiB through TiB, min, h, day, in, ft, mi, lb, °C, °F and K.
Here kb, Mb and Gb mean thousands, millions and billions of base pairs.
Use `*`, one `/` and powers `^2` or `^3` for products and rates such as
`reads/s`, `mg/L` or `m/s^2`. Temperatures stand alone. Prices in USD,
EUR and GBP can change denominators, for example `USD/lb` to `USD/kg`.
No currency exchange is performed. Custom labels work without conversion.
