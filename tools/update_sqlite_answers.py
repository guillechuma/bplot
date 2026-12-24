#!/usr/bin/env python3
"""Writes cli/sqlite_answers.json: queries on the example data with the answers real SQLite gives.

The tests run the same queries through `bplot`'s engine and compare. Run this after changing the
example data or the queries here. It needs Python with its usual sqlite3 module, and nothing else.
"""
import csv, json, pathlib, random, re, sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLES = ["cities", "countries", "penguins", "sales", "survey", "visits"]
MISSING = {"", "NA", "N/A", "NaN", "nan", "null", "None"}


def number(cell):
    """The same rule as `read_number` in cli/query.blood."""
    if re.match(r"-?0[0-9]", cell):
        return None
    try:
        return int(cell) if re.fullmatch(r"-?[0-9]+", cell) else float(cell)
    except ValueError:
        return None


def load(db, name):
    with open(ROOT / "examples" / f"{name}.csv", newline="") as f:
        head, *rows = csv.reader(f)
    rows = [[None if c.strip() in MISSING else c.strip() for c in r] for r in rows]
    kinds = []
    for i in range(len(head)):
        numeric = all(number(r[i]) is not None for r in rows if r[i] is not None)
        kinds.append("NUMERIC" if numeric else "TEXT")
        if numeric:
            for r in rows:
                r[i] = None if r[i] is None else number(r[i])
    db.execute(f'CREATE TABLE "{name}" ({", ".join(f"{chr(34)}{h}{chr(34)} {k}" for h, k in zip(head, kinds))})')
    db.executemany(f'INSERT INTO "{name}" VALUES ({",".join("?" * len(head))})', rows)


WRITTEN = """
SELECT product, sum(revenue) AS total FROM sales GROUP BY product ORDER BY total DESC
SELECT strftime('%Y-%m', day) AS month, city, sum(visits) AS n FROM visits GROUP BY 1, 2 ORDER BY 1, 2
SELECT v.city, c.country, round(1e5 * sum(v.visits) / c.residents, 3) AS rate FROM visits v JOIN cities c ON c.city = v.city GROUP BY 1 ORDER BY 1
SELECT c.city, count(v.visits) AS n FROM cities c LEFT JOIN visits v ON v.city = c.city AND v.visits > 200 GROUP BY 1 ORDER BY 1
SELECT c.country, x.city FROM countries c LEFT JOIN cities x ON x.country = c.country ORDER BY 1
SELECT species, sex, count(*) AS n, avg(body_mass_g) AS mean FROM penguins GROUP BY 1, 2 ORDER BY 1, 2
SELECT count(*) AS a, count(sex) AS b, count(DISTINCT sex) AS c, count(DISTINCT island) AS d FROM penguins
SELECT species, max(body_mass_g) - min(body_mass_g) AS spread FROM penguins GROUP BY 1 HAVING spread > 2000 ORDER BY 1
SELECT product, quarter, sum(revenue) OVER (PARTITION BY product ORDER BY quarter) AS running FROM sales ORDER BY 1, 2
SELECT product, quarter, revenue - lag(revenue) OVER (PARTITION BY product ORDER BY quarter) AS step FROM sales ORDER BY 1, 2
SELECT product, rank() OVER (ORDER BY sum(revenue) DESC) AS place FROM sales GROUP BY 1 ORDER BY 2
SELECT day, city, avg(visits) OVER (PARTITION BY city ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS smooth FROM visits ORDER BY 2, 1 LIMIT 40
WITH t AS (SELECT city, avg(visits) AS mean FROM visits GROUP BY 1) SELECT v.city, count(*) AS above FROM visits v JOIN t ON t.city = v.city WHERE v.visits > t.mean GROUP BY 1 ORDER BY 1
SELECT product, sum(CASE WHEN quarter = 'Q1' THEN revenue END) AS q1, sum(CASE WHEN quarter = 'Q4' THEN revenue END) AS q4 FROM sales GROUP BY 1 ORDER BY 1
SELECT product, sum(revenue) FILTER (WHERE change > 0) AS up FROM sales GROUP BY 1 ORDER BY 1
SELECT "group", answer, 100.0 * count(*) / sum(count(*)) OVER (PARTITION BY "group") AS share FROM survey GROUP BY 1, 2 ORDER BY 1, 2
SELECT species, body_mass_g FROM penguins WHERE body_mass_g > (SELECT avg(body_mass_g) + 1500 FROM penguins) ORDER BY 2, 1
SELECT country FROM countries WHERE country NOT IN (SELECT country FROM cities) ORDER BY 1
SELECT region, group_concat(country, '+') AS names FROM (SELECT * FROM countries ORDER BY country) GROUP BY 1 ORDER BY 1
SELECT 'q' || substr(quarter, 2) AS q, upper(product) AS p, length(product) AS n, replace(product, 's', 'z') AS z FROM sales ORDER BY 1, 2
SELECT 7/2 AS a, 7/2.0 AS b, -7/2 AS c, 7%3 AS d, -7%3 AS e, 1/0 AS f, round(2.5) AS g, round(-2.5) AS h, round(1.005, 2) AS i, abs(-3) AS j
SELECT NULL = NULL AS a, NULL IS NULL AS b, NULL AND 0 AS c, NULL OR 1 AS d, coalesce(NULL, 'x') AS e, nullif(1, 1) AS f, ifnull(NULL, 2) AS g, 'a' < 'B' AS h, 'a' = 'A' AS i
SELECT CAST('12abc' AS INTEGER) AS a, CAST(3.99 AS INTEGER) AS b, CAST(5 AS TEXT) || '!' AS c, '10' + 5 AS d, typeof(1 + 1.0) AS e, min(3, 1, 2) AS f, max('a', 'b') AS g
SELECT date('2024-01-31', '+1 month') AS a, strftime('%w', '2024-02-29') AS b, julianday('2024-03-01') - julianday('2024-02-01') AS c, date('2024-05-17', 'start of month', '-1 day') AS d, strftime('%j', '2024-12-31') AS e, date('2024-02-30') AS f
SELECT strftime('%w', day) AS weekday, avg(visits) AS mean FROM visits GROUP BY 1 ORDER BY 1
SELECT year, island, count(*) AS n FROM penguins GROUP BY year, island HAVING n > 40 ORDER BY 1, 2
SELECT a.city AS a, b.city AS b, count(*) AS days FROM visits a JOIN visits b ON a.day = b.day AND a.visits > b.visits GROUP BY 1, 2 ORDER BY 1, 2
SELECT city FROM cities UNION SELECT country FROM cities ORDER BY 1
SELECT country FROM countries INTERSECT SELECT country FROM cities ORDER BY 1
SELECT city, visits, ntile(4) OVER (ORDER BY visits, day, city) AS quarter FROM visits ORDER BY 2, day, 1 LIMIT 40
SELECT product, first_value(quarter) OVER w AS best FROM sales WINDOW w AS (PARTITION BY product ORDER BY revenue DESC) ORDER BY 1, 2
SELECT island, sum(body_mass_g) / 1000 AS kg, total(body_mass_g) AS t FROM penguins WHERE sex IS NULL GROUP BY 1 ORDER BY 1
SELECT CAST(body_mass_g / 500 AS INTEGER) * 500 AS bin, count(*) AS n FROM penguins WHERE body_mass_g IS NOT NULL GROUP BY 1 ORDER BY 1
SELECT DISTINCT species, island FROM penguins ORDER BY 1, 2
SELECT country, printf('%.1f', population / 1e6) AS millions FROM countries ORDER BY population DESC, 1
""".strip().splitlines()

NAMES = {"penguins": ["species", "island", "sex"], "sales": ["product", "quarter"], "visits": ["city"], "countries": ["region", "country"]}
NUMBERS = {
    "penguins": {"bill_length_mm": (32, 60), "bill_depth_mm": (13, 22), "flipper_length_mm": (172, 231), "body_mass_g": (2700, 6300), "year": (2007, 2009)},
    "sales": {"revenue": (10, 130), "change": (-11, 20)},
    "visits": {"visits": (80, 220)},
    "countries": {"gdp_per_person_usd": (2000, 90000), "life_expectancy": (54, 85), "population": (5000000, 1400000000)},
}


def made(r, db):
    """One random query. Ordering by every column makes the answer the same in any engine."""
    t = r.choice(list(NAMES))
    names, numbers = NAMES[t], list(NUMBERS[t])

    def condition(depth=0):
        if depth < 2 and r.random() < 0.35:
            return f"({condition(depth + 1)} {r.choice(['AND', 'OR'])} {condition(depth + 1)})"
        if r.random() < 0.15:
            return f"NOT ({condition(2)})"
        if r.random() < 0.5:
            c = r.choice(numbers)
            lo, hi = NUMBERS[t][c]
            a, b = sorted((r.randint(lo, hi), r.randint(lo, hi)))
            return r.choice([f"{c} {r.choice(['<', '<=', '>', '>=', '<>'])} {a}", f"{c} BETWEEN {a} AND {b}", f"{c} IS NOT NULL"])
        c = r.choice(names)
        values = [v for (v,) in db.execute(f"SELECT DISTINCT {c} FROM {t} WHERE {c} IS NOT NULL ORDER BY 1")]
        some = ", ".join(f"'{v}'" for v in r.sample(values, min(2, len(values))))
        v = r.choice(values)
        return r.choice([f"{c} = '{v}'", f"{c} IN ({some})", f"{c} NOT IN ({some})", f"{c} LIKE '%{v[1:3]}%'", f"{c} IS NULL", f"{c} > '{v}'"])

    def value():
        c, d = r.choice(numbers), r.choice(numbers)
        return r.choice([c, c, f"{c} + {d}", f"{c} * 2 - {d}", f"{c} / {r.randint(2, 9)}", f"{c} % 7", f"round({c} / 3.0, 1)", f"abs({c} - {d})", f"coalesce({c}, 0)", f"CASE WHEN {condition(2)} THEN {c} ELSE -1 END"])

    where = f" WHERE {condition()}" if r.random() < 0.7 else ""
    if r.random() < 0.65:
        by = r.sample(names, r.randint(1, min(2, len(names))))
        work = [r.choice([f"{r.choice(['sum', 'avg', 'min', 'max', 'count'])}({value()})", "count(*)", f"count(DISTINCT {r.choice(names + numbers)})"]) for _ in range(r.randint(1, 3))]
        columns = by + [f"{w} AS w{i}" for i, w in enumerate(work)]
        tail = f" GROUP BY {', '.join(by)}" + (f" HAVING count(*) > {r.randint(1, 20)}" if r.random() < 0.3 else "")
    elif r.random() < 0.5:
        columns = [f"{value()} AS w{i}" for i in range(r.randint(1, 3))] + [r.choice(names)]
        tail = ""
    else:
        by, c = r.choice(names), r.choice(numbers)
        f = r.choice(["sum", "avg", "max", "count"])
        columns = [by, c, f"{f}({c}) OVER (PARTITION BY {by} ORDER BY {c}) AS w0", f"dense_rank() OVER (ORDER BY {c} DESC) AS w1"]
        tail = ""
    order = ", ".join(f"{i + 1}{r.choice(['', ' DESC'])}" for i in range(len(columns)))
    return f"SELECT {', '.join(columns)} FROM {t}{where}{tail} ORDER BY {order} LIMIT 25"


def main():
    db = sqlite3.connect(":memory:")
    for name in TABLES:
        load(db, name)
    r = random.Random(1)
    out, seen = [], set()
    for sql in WRITTEN + [made(r, db) for _ in range(400)]:
        rows = db.execute(sql).fetchall()
        if rows and sql not in seen:
            seen.add(sql)
            out.append({"sql": sql, "rows": [["" if v is None else v for v in row] for row in rows]})
    with open(ROOT / "cli" / "sqlite_answers.json", "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False, separators=(",", ":")) for q in out) + "\n]\n")
    print(f"{len(out)} queries, answers from SQLite {sqlite3.sqlite_version}")


main()
