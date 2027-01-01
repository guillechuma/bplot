"""Exercise the installed-style CLI in an isolated working directory."""
import fcntl
import gzip
import json
import math
import os
import pty
import shutil
import statistics
import struct
import subprocess
import tempfile
import termios
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "target/bplot"


class Contract(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)
        (self.cwd / "examples").symlink_to(ROOT / "examples", target_is_directory=True)

    def cli(self, *args, stdin="", status=0):
        result = subprocess.run([BINARY, *args], input=stdin, cwd=self.cwd,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, status, (args, result.stderr, result.stdout[:500]))
        return result.stdout

    def replay(self, path):
        original = json.loads(self.cli("check", path))
        resolved = self.cli("check", path, "--resolved")
        report = json.loads(self.cli("draw", "-", "-o", "again.svg", stdin=resolved))
        # A resolved field has an explicit type, so guesses legitimately disappear.
        def results(d):
            return (d.get("rows"), d.get("warnings"), d.get("layers"),
                    [results(panel) for panel in d.get("plots", [])])

        self.assertEqual(results(original), results(report), path)
        return (self.cwd / "again.svg").read_bytes(), resolved

    def test_measurements(self):
        (self.cwd / "runs.csv").write_text(
            "run,latency_ms,other_s,temp_C,mixed\nA,250,0.3,0,250 ms\n"
            "B,500,0.6,10,0.5 s\nC,750,0.9,20,750 ms\n")
        description = json.loads(self.cli("describe", "runs.csv"))
        mixed = description["columns"][-1]
        self.assertEqual((mixed["unit"], mixed["range"]), ("ms", [250, 750]))
        args = ["draw", "runs.csv", "--x", "run", "--y", "mixed", "-o", "mixed.svg"]
        report = json.loads(self.cli(*args, "--y-display-unit", "s"))
        self.assertEqual(report["scales"][1]["title"], "Mixed (s)")
        self.assertEqual(report["scales"][1]["source_unit"], "ms")
        self.assertEqual([x["value"] for x in report["layers"][0]["values"]], [.25, .5, .75])
        error = json.loads(self.cli(*args, "--y-display-unit", "m", status=1))["errors"][0]
        self.assertEqual((error["code"], error["at"]), ("incompatible_units", "--y-display-unit"))
        for meaning, expected in (("number", [32, 50, 68]), ("delta", [0, 18, 36])):
            temperatures = {"data": "runs.csv", "aes": {"x": "run", "y": "temp_C"},
                            "fields": {"temp_C": {"type": meaning, "display_unit": "°F"}},
                            "layers": [{"geom": "point"}]}
            result = json.loads(self.cli("check", "-", stdin=json.dumps(temperatures)))
            self.assertEqual(result["scales"][1]["title"], "Temp (°F)")
            for row, value in zip(result["layers"][0]["values"], expected):
                self.assertAlmostEqual(row["value"], value)
        spec = {"data": "runs.csv", "aes": {"x": "run"},
                "layers": [{"geom": "point", "aes": {"y": name}}
                           for name in ("latency_ms", "other_s")]}
        report = json.loads(self.cli("check", "-", stdin=json.dumps(spec)))
        self.assertEqual(report["scales"][1]["unit"], "ms")
        self.assertEqual(report["layers"][1]["values"][1]["value"], 600)
        spec["fields"] = {"other_s": {"display_unit": "auto"}}
        (self.cwd / "units.json").write_text(json.dumps(spec))
        self.cli("draw", "units.json", "-o", "first.svg")
        svg, resolved = self.replay("units.json")
        self.assertEqual(svg, (self.cwd / "first.svg").read_bytes())
        self.assertEqual(json.loads(resolved)["fields"]["other_s"]["display_unit"], "ms")
        spec["fields"] = {"other_s": {"display_unit": "s"}, "latency_ms": {"display_unit": "ms"}}
        self.assertEqual(json.loads(self.cli("check", "-", stdin=json.dumps(spec), status=1))
                         ["errors"][0]["code"], "unit_conflict")
        spec["fields"] = {}
        spec["layers"] = [{"geom": "range", "aes": {"low": "latency_ms", "high": "other_s"}}]
        report = json.loads(self.cli("check", "-", stdin=json.dumps(spec)))
        self.assertGreater(report["scales"][1]["domain"][1], 899)
        spec["layers"][0]["aes"]["high"] = "temp_C"
        self.assertEqual(json.loads(self.cli("check", "-", stdin=json.dumps(spec), status=1))
                         ["errors"][0]["code"], "incompatible_units")

    def test_price_per_weight(self):
        args = ["draw", "examples/coffee.csv", "--query",
                "SELECT farm, price_usd_lb FROM data ORDER BY price_usd_lb DESC LIMIT 3",
                "--x", "farm", "--y", "price_usd_lb", "-o", "price.svg", "--y-display-unit"]
        result = json.loads(self.cli(*args, "USD/kg"))
        self.assertEqual(result["scales"][1]["source_unit"], "USD/lb")
        self.assertEqual(result["scales"][1]["title"], "Price (USD/kg)")
        highest = max(row["value"] for row in result["layers"][0]["values"])
        self.assertAlmostEqual(highest, 104 / 0.45359237)
        for invalid in ("kg", "EUR/kg"):
            error = json.loads(self.cli(*args, invalid, status=1))["errors"][0]
            self.assertEqual(error["code"], "incompatible_units")

    def test_scientific_replay(self):
        (self.cwd / "grid.csv").write_text(
            "x_s,y_m,z,g,id,w\n0,0,1,A,i,1\n1,0,2,A,j,2\n2,0,4,A,k,3\n"
            "0,1,2,B,i,2\n1,1,4,B,k,2\n2,1,8,B,j,2\n"
            "0,2,3,C,k,1\n1,2,7,C,j,2\n2,2,12,C,i,3\n")
        xy = {"x": "x_s", "y": "y_m"}
        grouped = {"x": "g", "y": "z"}
        cases = [
            (xy, [{"geom": "step", "stat": "mean"}]),
            ({"x": "z", "color": "g"}, [{"geom": "ecdf"}]),
            ({"y": "z", "color": "g"}, [{"geom": "qq"}]),
            ({"x": "z", "y": "g"}, [{"geom": "ridgeline"}]),
            (xy, [{"geom": "hexbin", "bins": 3}]),
            (dict(xy, color="z"), [{"geom": "hexbin", "bins": 3, "stat": "sum"}]),
            (dict(xy, color="z"), [{"geom": "contour", "bands": 4}]),
            (dict(xy, color="z"), [{"geom": "contour", "bands": 4, "filled": True}]),
            (grouped, [{"geom": "range", "weight": "w", "confidence": 0.9}]),
            (grouped, [{"geom": "range", "bootstrap": 1000, "confidence": 0.99}]),
            (grouped, [{"geom": "box"}, {"geom": "bracket", "paired_by": "id"}]),
            (xy, [{"geom": "point", "missing": "error"}]),
        ]
        for number, (aes, layers) in enumerate(cases):
            with self.subTest(case=number, layers=layers):
                spec = dict(data="grid.csv", aes=aes, layers=layers)
                if number == len(cases) - 1:
                    spec.update(aspect=1, scales={"x": {"type": "symlog", "secondary_unit": "ms"},
                                                  "y": {"secondary_unit": "cm"}})
                (self.cwd / "input.json").write_text(json.dumps(spec))
                report = json.loads(self.cli("draw", "input.json", "-o", "first.svg"))
                self.assertEqual(report["layers"][0]["geom"], layers[0]["geom"])
                svg, resolved = self.replay("input.json")
                self.assertEqual(svg, (self.cwd / "first.svg").read_bytes())
                self.assertEqual(json.loads(resolved)["layers"][0]["geom"], layers[0]["geom"])
                self.cli("draw", "-", "-o", "again.png", stdin=resolved)
                self.cli("draw", "input.json", "-o", "first.png")
                self.assertTrue((self.cwd / "again.png").read_bytes() == (self.cwd / "first.png").read_bytes())

    def test_inference_methods(self):
        (self.cwd / "samples.csv").write_text("g,v,w\nA,2,1\nA,3,2\nA,4,3\nB,4,1\nB,5,1\nB,6,1\n")
        def result(**options):
            spec = dict(data="samples.csv", aes={"x": "g", "y": "v"},
                        layers=[dict(geom="range", **options)])
            return json.loads(self.cli("check", "-", stdin=json.dumps(spec)))["layers"][0]
        ci = result(confidence=0.90)
        self.assertEqual(ci["confidence"], 0.90)
        self.assertAlmostEqual(ci["ranges"][0]["high"], 3 + 2.91998558035 / math.sqrt(3))
        weighted = result(weight="w", confidence=0.90)
        self.assertAlmostEqual(weighted["ranges"][0]["mean"], 20 / 6)
        self.assertAlmostEqual(weighted["ranges"][1]["low"], ci["ranges"][1]["low"])
        bootstrap = result(bootstrap=2000)
        self.assertEqual(bootstrap, result(bootstrap=2000))
        self.assertEqual(bootstrap["ranges"][0]["method"], "bootstrap")

    def test_gallery(self):
        recipes = json.loads(self.cli("guide", "recipes", "--json"))
        self.assertGreaterEqual(len(recipes), 50)
        for recipe in recipes:
            name = recipe["name"]
            with self.subTest(name=name):
                svg, resolved = self.replay(f"examples/{name}.json")
                self.assertTrue(svg == (ROOT / f"examples/{name}.svg").read_bytes(), name)
                for ext in (["png", "pdf"] if name == "journal" else ["png"]):
                    self.cli("draw", "-", "-o", f"again.{ext}", stdin=resolved)
                    self.assertTrue((self.cwd / f"again.{ext}").read_bytes() ==
                                    (ROOT / f"examples/{name}.{ext}").read_bytes(), (name, ext))
        print(f"Replayed {len(recipes)} gallery recipes")

    def test_line_labels(self):
        path = ROOT / "cli/fixtures/history.json"
        report = json.loads(self.cli("check", path))
        self.assertEqual(report["rows"], {"read": 243, "drawn": 243})
        self.assertFalse(report.get("warnings"))
        self.assertEqual(report["layers"][1]["marks"], 3)
        svg, _ = self.replay(path)
        texts = [e.text for e in ElementTree.fromstring(svg).findall(".//{*}text")]
        for name in ("Engine", "Tests", "CLI + viewer"):
            self.assertEqual(texts.count(name), 1)
        invalid = json.loads(path.read_text())
        invalid["layers"][1]["stat"] = "smooth"
        error = json.loads(self.cli("check", "-", stdin=json.dumps(invalid), status=1))
        self.assertEqual(error["errors"][0]["code"], "not_for_geom")
        self.cli("draw", path, "-o", "original.svg")
        self.assertTrue(svg == (self.cwd / "original.svg").read_bytes())

    def test_precision(self):
        def layer(geom, *args):
            return json.loads(self.cli("draw", "values.csv", "--x", "g", "--y", "v",
                                       "--geom", geom, "-o", "chart.svg", *args))["layers"][0]

        for offset, scale in [(0, 1), (1000000, 1), (0, 1e-4)]:
            data = "g,v\n" + "".join(f"{g},{offset + scale * i / 10}\n"
                                    for i, g in enumerate("AAABBB", 1))
            (self.cwd / "values.csv").write_text(data)
            interval = layer("range")["ranges"][0]
            self.assertAlmostEqual((interval["mean"] - offset) / scale, .2, delta=1e-8)
            self.assertAlmostEqual((interval["high"] - interval["low"]) / scale,
                                   2 * 4.3027 * .1 / math.sqrt(3), delta=1e-8)
            a, b = layer("bar", "--stat", "mean")["values"]
            self.assertAlmostEqual((b["value"] - a["value"]) / scale, .3, delta=1e-8)
            box = layer("box")["spreads"][0]
            self.assertAlmostEqual((box["q3"] - box["q1"]) / scale, .1, delta=1e-8)
            spec = dict(data="values.csv", aes={"x": "g", "y": "v"},
                        layers=[{"geom": "box"}, {"geom": "bracket"}])
            checked = json.loads(self.cli("check", "-", stdin=json.dumps(spec)))
            test = checked["layers"][1]["comparisons"][0]
            self.assertAlmostEqual(test["statistic"], -3 * math.sqrt(1.5), delta=1e-8)

    def test_fit_and_cloud_precision(self):
        xs = list(range(40))
        ys = [1000000.1 + 1.23456789 * x + (x % 3) / 10 for x in xs]
        (self.cwd / "fit.csv").write_text("x,y\n" + "".join(f"{x},{y}\n" for x, y in zip(xs, ys)))
        spec = dict(data="fit.csv", aes={"x": "x", "y": "y"},
                    layers=[{"geom": "point"}, {"geom": "trend"}])
        point, trend = json.loads(self.cli("check", "-", stdin=json.dumps(spec)))["layers"]
        cloud, fit = point["clouds"][0], trend["fits"][0]
        self.assertEqual(cloud["y"], [min(ys), statistics.median(ys), max(ys)])
        r = statistics.correlation(xs, ys)
        self.assertAlmostEqual(cloud["r"], r, delta=1e-12)
        self.assertAlmostEqual(fit["r2"], r*r, delta=1e-12)
        expected = statistics.linear_regression(xs, ys)
        self.assertAlmostEqual(fit["slope"], expected.slope, delta=1e-10)
        self.assertAlmostEqual(fit["intercept"], expected.intercept, delta=1e-8)

    def test_mixed_sql(self):
        for value in ("<5", "5"):
            (self.cwd / "mix.csv").write_text(f"g,v\nA,9\nA,10\nA,{value}\nB,11\nB,12\n")
            args = ["mix.csv", "--query", "SELECT g, avg(v) AS average FROM data GROUP BY g"]
            xy = ["--x", "g", "--y", "average"]
            for report in (json.loads(self.cli("describe", *args)),
                           json.loads(self.cli("suggest", *args, *xy))["recommended"],
                           json.loads(self.cli("draw", *args, *xy, "--geom", "bar", "-o", "out.svg"))):
                warnings = [w["at"] for w in report.get("warnings", []) if w["code"] == "text_in_numbers"]
                self.assertEqual(warnings, ["query"] if value == "<5" else [])

    def test_export(self):
        (self.cwd / "visits.csv").write_text("wrong,file\n1,2\n")
        for path in ("examples/lines.json", "examples/night-trains.json", "examples/figure.json"):
            exported = self.cli("draw", path, "--spec")
            self.cli("draw", "-", "-o", "copy.svg", stdin=exported)
            self.assertTrue((self.cwd / "copy.svg").read_bytes() ==
                            (ROOT / path).with_suffix(".svg").read_bytes(), path)
        folder = self.cwd / "plot files"
        folder.mkdir()
        (folder / "d.csv").write_text("x,y\n1,2\n2,3\n")
        part = dict(aes={"x": "x", "y": "y"}, layers=[{"geom": "point"}])
        spec = dict(plots=[dict(part, data={"source": "d.csv"}, query="SELECT * FROM source"),
                           dict(part, data=str(folder / "d.csv"))])
        (folder / "f.json").write_text(json.dumps(spec))
        self.replay("plot files/f.json")
        self.cli("check", "-", stdin=self.cli("draw", "plot files/f.json", "--spec"))
        spec = dict(part, data="-")
        (folder / "stdin.json").write_text(json.dumps(spec))
        self.assertEqual(json.loads(self.cli("draw", "plot files/stdin.json", "--spec"))["data"], "-")
        self.cli("draw", "examples/lines.json", "--save-spec", "missing/new.json", status=1)
        self.assertFalse((self.cwd / "plot.png").exists())

    def test_shared_results_keep_panel_facts_separate(self):
        (self.cwd / "d.csv").write_text("x,y\n1,2\n2,3\n3,4\n")
        part = dict(aes={"x": "x", "y": "y"}, layers=[{"geom": "point"}])
        named = dict(part, facts={"n": "SELECT count(*) FROM data"}, labels={"title": "{n} rows"})
        filtered = dict(part, query="SELECT * FROM data WHERE x > 1")
        spec = dict(data="d.csv", plots=[part, filtered, named, part, filtered])
        panels = json.loads(self.cli("check", "-", stdin=json.dumps(spec)))["plots"]
        self.assertEqual([p["rows"]["drawn"] for p in panels], [3, 2, 3, 3, 2])
        self.assertEqual([bool(p.get("facts")) for p in panels], [False, False, True, False, False])
        self.assertEqual(panels[1]["tables"], panels[4]["tables"])

    def test_piped_data(self):
        flags = ["--x", "flipper_length_mm", "--y", "body_mass_g", "--color", "species"]
        file = json.loads(self.cli("draw", "examples/penguins.csv", *flags, "-o", "file.png"))
        piped = json.loads(self.cli("draw", "-", *flags, "-o", "piped.png", stdin=(ROOT / "examples/penguins.csv").read_text()))
        self.assertEqual({**file, "output": ""}, {**piped, "output": ""})
        self.assertEqual((self.cwd / "file.png").read_bytes(), (self.cwd / "piped.png").read_bytes())

        # Standard input can only be read once, also when another plot can't be drawn.
        box = {"aes": {"x": "species", "y": "body_mass_g"}, "layers": [{"geom": "box"}]}
        spec = {"data": "-", "plots": [{**box, "data": "none.csv"}, box, {"aes": {"x": "body_mass_g"}, "layers": [{"geom": "density"}]}]}
        (self.cwd / "f.json").write_text(json.dumps(spec))
        failed = json.loads(self.cli("check", "f.json", stdin=(ROOT / "examples/penguins.csv").read_text(), status=1))
        self.assertEqual([(e["code"], e["at"]) for e in failed["errors"]], [("cannot_read", "plots[0].data")])

        # Only too much data is too much data.
        folder = os.open(self.cwd, os.O_RDONLY)
        self.addCleanup(os.close, folder)
        failed = subprocess.run([BINARY, "draw", "-", *flags], stdin=folder, cwd=self.cwd, capture_output=True, text=True)
        self.assertEqual(json.loads(failed.stdout)["errors"][0]["code"], "cannot_read")

    def test_large_files(self):
        """A large file is read in pieces, and a pipe isn't, so both have to draw the same."""
        with (self.cwd / "large.csv").open("w") as out:
            out.write("value,kind,text,other,time\n")
            for i in range(600_000):
                out.write(f"{i * 7919 % 100003 / 8},group {i * i % 7},some more text,{i * 31 % 977},2024-{i % 12 + 1:02}-{i % 28 + 1:02}T{i % 24:02}:{i % 60:02}:00\n")
        os.mkfifo(self.cwd / "fifo.csv")
        # Axes have no flags, so these are specs.
        axes = {"aes": {"x": "value", "y": "other"}, "layers": [{"geom": "trend"}], "scales": {"x": {"type": "log", "domain": [10, 9000]}}}
        dates = {"aes": {"x": "time"}, "layers": [{"geom": "histogram", "bins": 12}], "scales": {"x": {"domain": ["2024-02-01", "2024-11-15T12:00"]}}}
        days = {"aes": {"x": "time", "y": "other"}, "layers": [{"geom": "bar", "stat": "mean"}], "fields": {"time": "weekday", "other": {"unit": "mm"}}}
        for flags in (["--x", "value", "--geom", "histogram"], ["--x", "value", "--geom", "histogram", "--bins", "9", "--color", "kind"],
                      ["--y", "kind", "--geom", "bar"], ["--x", "kind", "--y", "value", "--geom", "bar", "--stat", "sum"],
                      ["--x", "value", "--y", "kind", "--geom", "point", "--stat", "mean"],
                      ["--x", "value", "--y", "other", "--color", "kind", "--geom", "trend"],
                      ["--x", "value", "--y", "other", "--geom", "tile"], ["--x", "kind", "--y", "other", "--color", "value", "--geom", "tile", "--stat", "mean"],
                      ["--x", "value", "--y", "other", "--geom", "hexbin"],
                      ["--x", "value", "--y", "other", "--geom", "trend", "--facet", "kind"], ["--x", "value", "--y", "other", "--geom", "tile", "--facet", "kind"],
                      ["--x", "time", "--y", "other", "--geom", "trend"], ["--x", "time", "--y", "other", "--geom", "tile"], axes, dates, days,
                      # These need every value, but not every column.
                      ["--x", "kind", "--y", "value", "--geom", "box"], ["--x", "value", "--geom", "density"]):
            reports, pictures, memory = [], [], []
            for file in ("large.csv", "-", "fifo.csv"):
                feeder = subprocess.Popen(["cp", "large.csv", "fifo.csv"], cwd=self.cwd) if file == "fifo.csv" else None
                with (self.cwd / "large.csv").open() as data, tempfile.TemporaryFile() as out:
                    (self.cwd / "axes.json").write_text(json.dumps({"data": file, **(flags if isinstance(flags, dict) else {})}))
                    child = subprocess.Popen([BINARY, "draw", *(["axes.json"] if isinstance(flags, dict) else [file, *flags]), "-o", "p.svg", "--json"], cwd=self.cwd, stdin=data, stdout=out)
                    _, status, usage = os.wait4(child.pid, 0)
                    child.returncode = os.waitstatus_to_exitcode(status)
                    self.assertEqual(child.returncode, 0)
                    out.seek(0)
                    reports.append(json.load(out))
                if feeder:
                    self.assertEqual(feeder.wait(30), 0)
                pictures.append((self.cwd / "p.svg").read_bytes())
                memory.append(usage.ru_maxrss)
            self.assertEqual(reports[0]["rows"]["read"], 600_000)
            self.assertEqual(reports[0]["rows"]["drawn"] == 600_000, not (isinstance(flags, dict) and "scales" in flags))
            self.assertEqual(reports[0], reports[1])
            self.assertEqual(reports[0], reports[2])
            self.assertEqual(len(set(pictures)), 1)
            # Otherwise it was read whole, which draws the same.
            needs_values = isinstance(flags, list) and flags[-1] in ("box", "density")
            self.assertLess(memory[0] * (1.4 if needs_values else 2), memory[1], flags)
        # Opening a pipe twice can lose what is in it, but only now and then.
        os.mkfifo(self.cwd / "small.csv")
        small = json.dumps({"data": "small.csv", "aes": {"x": "k"}, "layers": [{"geom": "bar"}]})
        for _ in range(100):
            # The shell writes as soon as the pipe is open.
            feeder = subprocess.Popen(["sh", "-c", "printf 'v,k\\n1,a\\n2,b\\n' > small.csv"], cwd=self.cwd)
            try:
                self.assertEqual(json.loads(self.cli("check", "-", stdin=small))["rows"]["drawn"], 2)
                self.assertEqual(feeder.wait(10), 0)
            finally:
                feeder.kill()
                feeder.wait()
        # A file is read in pieces for all plots of a figure. If one needs every value, the used columns are kept.
        bars = {"aes": {"x": "kind", "color": "kind"}, "layers": [{"geom": "bar"}]}
        for last, fewer in (({"aes": {"x": "value", "color": "kind"}, "layers": [{"geom": "histogram", "bins": 9}]}, True),
                            ({"aes": {"x": "kind", "y": "value"}, "layers": [{"geom": "box"}]}, False)):
            reports, pictures, memory = [], [], []
            for file in ("large.csv", "fifo.csv"):
                # Paths start at the folder of the spec.
                (self.cwd / "sub").mkdir(exist_ok=True)
                (self.cwd / "sub" / "f.json").write_text(json.dumps({"data": f"../{file}", "plots": [bars, last], "fields": {"kind": {"levels": [f"group {i}" for i in (4, 2, 1, 0)]}}}))
                feeder = subprocess.Popen(["cp", "large.csv", "fifo.csv"], cwd=self.cwd) if file == "fifo.csv" else None
                with tempfile.TemporaryFile() as out:
                    child = subprocess.Popen([BINARY, "draw", "sub/f.json", "-o", "p.svg", "--json"], cwd=self.cwd, stdout=out)
                    _, status, usage = os.wait4(child.pid, 0)
                    child.returncode = os.waitstatus_to_exitcode(status)
                    out.seek(0)
                    reports.append(json.load(out))
                if feeder:
                    self.assertEqual(feeder.wait(30), 0)
                self.assertEqual(child.returncode, 0, reports[-1])
                pictures.append((self.cwd / "p.svg").read_bytes())
                memory.append(usage.ru_maxrss)
            self.assertEqual(reports[0], reports[1])
            self.assertEqual(pictures[0], pictures[1])
            self.assertLess(memory[0] * (2 if fewer else 1.4), memory[1])
        # A gzip file is unpacked in pieces, unless it comes from a pipe. That takes more memory than a file that isn't packed.
        # Linux hides how much, because what it says is never less than this Python uses.
        with (self.cwd / "large.csv").open("rb") as plain, gzip.open(self.cwd / "large.csv.gz", "wb", 1) as packed:
            shutil.copyfileobj(plain, packed)
        for flags in (["--x", "value", "--geom", "histogram"], ["--x", "kind", "--y", "value", "--geom", "bar", "--stat", "mean"], ["--x", "kind", "--y", "value", "--geom", "box"], ["--x", "time", "--y", "other", "--geom", "trend"]):
            reports, memory = [], []
            for file in ("large.csv", "large.csv.gz", "-"):
                with (self.cwd / "large.csv.gz").open("rb") as data, tempfile.TemporaryFile() as out:
                    child = subprocess.Popen([BINARY, "draw", file, *flags, "-o", "p.svg", "--json"], cwd=self.cwd, stdin=data, stdout=out)
                    _, status, usage = os.wait4(child.pid, 0)
                    child.returncode = os.waitstatus_to_exitcode(status)
                    out.seek(0)
                    reports.append((json.load(out), (self.cwd / "p.svg").read_bytes()))
                memory.append(usage.ru_maxrss)
            self.assertEqual(reports[0], reports[1])
            self.assertEqual(reports[0], reports[2])
            self.assertLess(memory[1] * 1.4, memory[2], flags)
        # A query can use columns that no key names, and so does the search for subjects that are in two groups.
        total = {"query": "SELECT kind, sum(other) AS total FROM data GROUP BY kind", "aes": {"x": "kind", "y": "total"}, "layers": [{"geom": "bar"}]}
        figure = json.loads(self.cli("check", "-", stdin=json.dumps({"data": "large.csv", "plots": [last, total]})))
        self.assertEqual(figure["plots"][1]["rows"]["drawn"], 4)
        with (self.cwd / "pairs.csv").open("w") as out:
            out.write("patient,arm,v,text\n")
            out.writelines(f"p{i % 150_000},{'before' if i < 150_000 else 'after'},{i * 7919 % 1003 / 8},some more text\n" for i in range(300_000))
        pairs = {"data": "pairs.csv", "aes": {"x": "arm", "y": "v"}, "layers": [{"geom": "box"}, {"geom": "bracket", "stat": "welch", "pairs": [["before", "after"]]}]}
        self.assertEqual([w["code"] for w in json.loads(self.cli("check", "-", stdin=json.dumps(pairs)))["warnings"]], ["paired_rows"])
        # A spec that is described isn't reduced for its chart.
        histogram = {"data": "large.csv", "aes": {"x": "value"}, "layers": [{"geom": "histogram", "bins": 9}]}
        (self.cwd / "h.json").write_text(json.dumps(histogram))
        described = json.loads(self.cli("describe", "h.json"))
        self.assertEqual((described["rows"], described["columns"][2]["missing"]), (600_000, 0))
        plots = [{k: v for k, v in histogram.items() if k != "data"}, {"aes": {"x": "kind"}, "layers": [{"geom": "bar"}]}]
        figure = json.loads(self.cli("check", "-", stdin=json.dumps({"data": "large.csv", "plots": plots})))
        self.assertEqual([p["rows"]["drawn"] for p in figure["plots"]], [600_000] * 2)

    def in_terminal(self, columns, rows):
        """The lines that `show` writes in a terminal of this size."""
        child, terminal = pty.fork()
        if child == 0:
            fcntl.ioctl(1, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, 0, 0))
            plain = {**os.environ, "TERM": "xterm", "NO_COLOR": "1"}
            os.execve(BINARY, [BINARY, "show", str(ROOT / "examples/lines.json"), "--style", "characters"], plain)
        written = b""
        try:
            while part := os.read(terminal, 65536):
                written += part
        except OSError:
            pass  # Linux says that the program closed its end with an error.
        os.close(terminal)
        self.assertEqual(os.waitpid(child, 0)[1], 0, written[-500:])
        return written.decode().splitlines()

    def test_show_fits_the_terminal(self):
        narrow, wide = self.in_terminal(60, 24), self.in_terminal(90, 40)
        # Only the plot has dots, and its lines go nearly to the edge. Without a size, it would be 100 wide.
        widest = [max(len(line) for line in lines if any("⠀" < c <= "⣿" for c in line)) for lines in (narrow, wide)]
        self.assertTrue(50 < widest[0] <= 60 and 80 < widest[1] <= 90, widest)

    def test_help_and_pipes(self):
        self.assertEqual(self.cli("help", "draw"), self.cli("draw", "--help"))
        self.assertEqual(json.loads(self.cli("help", "fake", status=2))["errors"][0]["code"], "wrong_usage")
        self.assertIn("Visits grew", self.cli("show", "examples/lines.json", "--style", "characters"))
        self.assertEqual(json.loads(self.cli("show", "examples/lines.json", status=1))["errors"][0]["code"], "no_terminal")
        report = json.loads(self.cli("check", "examples/figure.json"))
        self.assertEqual([p["rows"]["drawn"] for p in report["plots"]], [342] * 3)
        self.assertEqual(report["rows"]["drawn"], 1026)


if __name__ == "__main__":
    unittest.main()
