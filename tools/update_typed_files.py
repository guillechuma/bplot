#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pyarrow==27.0.0", "duckdb"]
# ///
"""Writes cli/typed/: small Parquet and Arrow files with every type of column, made by pyarrow and DuckDB, and
cells.json with the text that bplot should read in them.

    uv run tools/update_typed_files.py
"""
import datetime as dt
import json
import random
from decimal import Decimal, getcontext
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.feather as feather
import pyarrow.parquet as parquet

OUT = Path(__file__).resolve().parent.parent / "cli" / "typed"
ROWS = 60
getcontext().prec = 60
rng = random.Random(1)


def some(make):
    """A column with a missing value in about every tenth row."""
    return [None if rng.random() < 0.1 else make(i) for i in range(ROWS)]


def moment(step):
    return lambda i: dt.datetime(1950 + i * 7 % 150, 1 + i % 12, 1 + i % 28, i % 24, i % 60, i * 7 % 60, rng.choice([0, 250_000, step]))


COLUMNS = {
    "i8": (some(lambda i: rng.randint(-128, 127)), pa.int8()),
    "i16": (some(lambda i: rng.randint(-(2**15), 2**15 - 1)), pa.int16()),
    "i32": (some(lambda i: rng.randint(-(2**31), 2**31 - 1)), pa.int32()),
    "i64": (some(lambda i: rng.choice([-(2**63), 2**63 - 1, i])), pa.int64()),
    "u8": (some(lambda i: rng.randint(0, 255)), pa.uint8()),
    "u32": (some(lambda i: rng.randint(0, 2**32 - 1)), pa.uint32()),
    "u64": (some(lambda i: rng.choice([2**64 - 1, i])), pa.uint64()),
    "f32": (some(lambda i: rng.randint(-99, 99) / 8), pa.float32()),
    "f64": (some(lambda i: rng.uniform(-9, 9) * 10 ** rng.randint(-20, 20)), pa.float64()),
    "flag": (some(lambda i: rng.random() < 0.5), pa.bool_()),
    "word": (some(lambda i: rng.choice(["Málaga", 'a "b", c', "north", "northern", "x" * 40])), pa.string()),
    "day": (some(lambda i: dt.date(1900 + i * 5, 1 + i % 12, 1 + i % 28)), pa.date32()),
    "seconds": (some(lambda i: moment(0)(i).replace(microsecond=0)), pa.timestamp("s")),
    "millis": (some(moment(1000)), pa.timestamp("ms")),
    "micros": (some(moment(1)), pa.timestamp("us")),
    "nanos": (some(moment(1)), pa.timestamp("ns")),
    "clock": (some(lambda i: dt.time(i % 24, i % 60, i % 59, 250_000)), pa.time64("us")),
    "took": (some(lambda i: dt.timedelta(seconds=i * 100, milliseconds=500)), pa.duration("ns")),
    "price": (some(lambda i: Decimal(rng.randint(-(10**8), 10**8)).scaleb(-2)), pa.decimal128(9, 2)),
    "huge": (some(lambda i: Decimal(rng.randint(-(10**30), 10**30)).scaleb(-10)), pa.decimal128(38, 10)),
    "midnight": ([dt.datetime(2024, 1, 1) + dt.timedelta(days=i) for i in range(ROWS)], pa.timestamp("ns")),
    "nothing": ([None] * ROWS, pa.string()),
}


def clock(seconds, micros):
    return f"{seconds // 3600}:{seconds // 60 % 60:02}:{seconds % 60:02}" + (f".{micros:06}".rstrip("0") if micros else "")


def text(name, x):
    if x is None:
        return ""
    kind = COLUMNS[name][1]
    if pa.types.is_boolean(kind):
        return str(x).lower()
    if name == "midnight":
        return x.strftime("%Y-%m-%d")
    if pa.types.is_timestamp(kind):
        return x.strftime("%Y-%m-%d %H:%M:%S") + (f".{x.microsecond:06}".rstrip("0") if x.microsecond else "")
    if pa.types.is_time(kind):
        return clock(x.hour * 3600 + x.minute * 60 + x.second, x.microsecond)
    if pa.types.is_duration(kind):
        return clock(x.days * 86400 + x.seconds, x.microseconds)
    if pa.types.is_decimal(kind):
        return format(x, "f")
    return str(x)


OUT.mkdir(exist_ok=True)
table = pa.table({name: pa.array(values, type=kind) for name, (values, kind) in COLUMNS.items()})
(OUT / "cells.json").write_text(json.dumps({n: [text(n, x) for x in v] for n, (v, _) in COLUMNS.items()}, ensure_ascii=False, separators=(",", ":")).replace("],", "],\n") + "\n")

delta = {f.name: "DELTA_BYTE_ARRAY" if pa.types.is_string(f.type) else "BYTE_STREAM_SPLIT" if pa.types.is_floating(f.type) else "DELTA_BINARY_PACKED"
         for f in table.schema if not pa.types.is_boolean(f.type) and not pa.types.is_decimal(f.type)}
parquet.write_table(table, OUT / "plain.parquet", compression="none", use_dictionary=False)
parquet.write_table(table, OUT / "words.parquet", compression="snappy", row_group_size=25)
parquet.write_table(table, OUT / "delta.parquet", compression="zstd", use_dictionary=False, column_encoding=delta, data_page_version="2.0")
parquet.write_table(table, OUT / "int96.parquet", compression="lz4", use_deprecated_int96_timestamps=True)
feather.write_feather(table, OUT / "lz4.arrow", compression="lz4", chunksize=25)
shared = table.set_column(table.schema.get_field_index("word"), "word", table["word"].dictionary_encode())
with pa.ipc.new_stream(OUT / "stream.arrows", shared.schema) as out:
    out.write_table(shared)

# Columns that don't fit in a table, between two that do.
odd = pa.table({
    "id": [1, 2, 3], "tags": [["a"], [], None], "nested": [{"p": 1, "q": {"r": 2}}] * 3, "raw": [b"\x00"] * 3,
    "when": pa.array([dt.datetime(2024, 1, 1, 12)] * 3, type=pa.timestamp("us", tz="Europe/Madrid")), "last": ["x", "y", "z"],
})
parquet.write_table(odd, OUT / "odd.parquet", compression="gzip")
feather.write_feather(odd, OUT / "odd.arrow", compression="uncompressed")
parquet.write_table(odd.select(["id"]), OUT / "brotli.parquet", compression="brotli")
# Only its last column can't be read.
parquet.write_table(odd.select(["id", "last", "when"]), OUT / "partly.parquet", compression={"id": "none", "last": "none", "when": "brotli"})
# Several groups of rows. The first has no numbers, and the last a time that isn't midnight.
many = range(2000)
groups = pa.table({
    "name": [None if i % 11 == 0 else ["Málaga", "north", "a,b", " c "][i * i % 7 % 4] for i in many],
    "tags": [[i] for i in many],
    "v": pa.array([None if i < 300 or i % 13 == 0 else i * 7919 % 1000 / 4 for i in many], type=pa.float64()),
    "n": [i * i % 37 for i in many],
    "midnight": pa.array([dt.datetime(2024, 1, 1 + i * i % 5) for i in many], type=pa.timestamp("ns")),
    "late": pa.array([dt.datetime(2024, 1, 1 + i % 4, 12 if i == 1999 else 0) for i in many], type=pa.timestamp("us", tz="UTC")),
    "slash": [f"{1 + i % 28}/12/2024" for i in many],
})
parquet.write_table(groups, OUT / "groups.parquet", row_group_size=300, data_page_size=512)
parquet.write_table(pa.table({" v ": [1, 2, 3], "k": ["a", "b", "a"]}), OUT / "spaces.parquet")
# Enough rows that bplot reads its groups one at a time.
large = pa.table({"k": pa.array(["a", "b", "c"]).take(pa.array([i % 3 for i in range(600_000)])), "v": pa.array([i % 5 for i in range(600_000)], type=pa.int8())})
parquet.write_table(large, OUT / "large.parquet", compression="zstd", row_group_size=250_000)
duckdb.sql(f"COPY (SELECT range AS id, ('00000000-0000-4000-8000-00000000000' || range)::UUID AS u FROM range(3)) TO '{OUT}/uuid.parquet'")
