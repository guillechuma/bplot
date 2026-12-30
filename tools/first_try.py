"""Measure how often an agent that only has the guide draws the plot it was asked for: goal 2 of the project.

    python3 tools/first_try.py [-k TEXT] [--budget 1] [--runs 1] [--binary target/bplot] [--model NAME] [--keep FOLDER]

Each request goes to a new agent, `claude -p` without skills, memory or this repository. A stand-in for bplot keeps
every plot it draws. A try is a drawing saved as plot.png, or a `check` or `draw` that fails. The checks work out the answers from the
data themselves and leave open whatever the request does.

Agents cost money, about $0.25 for each request, so no release needs this and it isn't part of CI. It stops before it
spends more than --budget. That is enough for a few requests, picked at random without -k, which show what agents get
wrong but not how often. Look at the pictures of --keep before trusting a number that changed. After a change to
the checks, --again judges what --keep kept, without new agents.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]

# The most that one agent can spend, in dollars. They usually need half of it.
EACH = 0.5


class Purse:
    """Lets an agent start only if all that are running could spend their most without passing the budget."""

    def __init__(self, budget):
        self.left, self.running, self.change = budget + 1e-9, 0, threading.Condition()

    def take(self):
        with self.change:
            self.change.wait_for(lambda: self.left >= EACH or self.running == 0)
            if self.left < EACH:
                return False
            self.left -= EACH
            self.running += 1
            return True

    def give_back(self, spent):
        with self.change:
            self.left += EACH - spent
            self.running -= 1
            self.change.notify_all()

# Stands in for bplot, and draws everything once more for the checks. Its last lines pass the real answer on.
STAND_IN = '''#!/usr/bin/env python3
import json, os, subprocess, sys
from pathlib import Path
real, log, args = BINARY, Path(LOG), sys.argv[1:]
command = args[0] if args else ""
data = sys.stdin.buffer.read() if "-" in args[1:] else None
done = subprocess.run([real, *args], input=data, capture_output=True)
if command in ("draw", "check") and not {"--help", "-h", "--spec"} & set(args) and (command == "draw" or done.returncode):
    n = len(list(log.glob("*.try")))
    entry = {"args": args, "ok": done.returncode == 0, "said": (done.stdout + done.stderr).decode(errors="replace")[:3000]}
    if entry["ok"]:
        plain, skip = [], False
        for a in args:
            if skip: skip = False
            elif a in ("-o", "--output", "--save-spec"): skip = True
            elif not a.startswith(("--output=", "--save-spec=")) and a != "--json": plain.append(a)
        again = subprocess.run([real, *plain, "-o", str(log / f"{n}.png"), "--save-spec", str(log / f"{n}.json"), "--json"], input=data, capture_output=True)
        if again.returncode == 0:
            entry["report"], entry["spec"] = json.loads(again.stdout), json.loads((log / f"{n}.json").read_text())
        else: entry["broken"] = again.stdout.decode(errors="replace")
    (log / f"{n}.try").write_text(json.dumps(entry))
sys.stdout.buffer.write(done.stdout); sys.stderr.buffer.write(done.stderr)
sys.exit(done.returncode)
'''


def rows(name):
    with (ROOT / "examples" / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def grouped(name, by, value, how, keep=lambda r: True):
    groups = defaultdict(list)
    for r in rows(name):
        if keep(r) and r[value] != "":
            groups[tuple(r[b] for b in by)].append(float(r[value]))
    return {k: how(v) for k, v in groups.items()}


class Drawn:
    """One plot, with questions that don't depend on how the spec says it."""

    def __init__(self, entry):
        self.report, self.spec, self.wrong = entry["report"], entry["spec"], []

    def need(self, holds, what):
        if not holds:
            self.wrong.append(what)

    def geoms(self):
        return {layer["geom"] for layer in self.report["layers"]}

    def scale(self, channel):
        return next((s for s in self.report["scales"] if s["channel"] == channel), {})

    def names(self, channel):
        return [str(n) for n in self.scale(channel).get("levels", [])]

    def across(self):
        """The names along whichever axis has names, from the left or from the top."""
        return self.names("x") or self.names("y")

    def shows(self, expected, what, scale=1):
        found = [abs(v["value"]) for layer in self.report["layers"] for v in layer.get("values", []) if v.get("value") is not None]
        lost = [e for e in expected if not any(abs(f - e * s) <= abs(e * s) * 0.006 + 1e-9 for f in found for s in (1, scale))]
        self.need(not lost, f"{what}: {len(lost)} of {len(expected)} values aren't in the plot, such as {lost[:2]}")

    def title(self):
        return " ".join(str(v) for k, v in {**self.spec.get("labels", {}), **self.report.get("labels", {})}.items() if k in ("title", "subtitle"))


def relation(p):
    p.need("point" in p.geoms(), "no points")
    p.need(p.report["rows"]["drawn"] == 342, "not every penguin is drawn")
    # A query may turn grams into kilograms, under another name.
    clouds = [c for layer in p.report["layers"] for c in layer.get("clouds", [])]
    ends = [(min(c[side][0] for c in clouds), max(c[side][2] for c in clouds)) for side in ("x", "y")] if clouds else []
    p.need(any(e == (172, 231) for e in ends) and any(e in ((2700, 6300), (2.7, 6.3)) for e in ends), "other values on the axes")
    p.need(len(p.names("color")) == 3, "species don't have colors")


def by_sex(p):
    p.shows(grouped("penguins", ["species", "sex"], "body_mass_g", statistics.mean, lambda r: r["sex"] in ("male", "female")).values(), "means")
    p.need("bar" in p.geoms(), "no bars")
    p.need(len(p.across()) in (2, 3) and len(p.names("color")) in (2, 3), "bars for unknown sex, or not side by side")
    p.need(not any(layer.get("position") in ("stack", "fill") for layer in p.spec["layers"]), "bars are stacked")


def dearest(p):
    p.need("point" in p.geoms() and p.report["rows"]["drawn"] == 48, "not every coffee has a point")
    words = [layer for layer in p.report["layers"] if layer["geom"] == "text"]
    p.need(sum(layer["marks"] for layer in words) == 3, "not three labels")
    p.need({p.scale("x").get("column"), p.scale("y").get("column")} == {"cupping_score", "price_usd_lb"} or p.spec.get("query"), "other columns on the axes")


def commute(p):
    medians = grouped("commutes", ["mode"], "minutes", statistics.median)
    order = [k[0] for k in sorted(medians, key=medians.get)]
    p.need(p.geoms() & {"box", "density"}, "the spread isn't shown by boxes or violins")
    p.need(p.report["rows"]["drawn"] == 720, "not every commute is used")
    # A name may say more, such as its median.
    p.need(len(p.across()) == 3 and all(a.startswith(o) for a, o in zip(p.across(), order)), f"modes are in the order {p.across()}, not {order}")


def wealth(p):
    p.need("point" in p.geoms() and p.report["rows"]["drawn"] == 14, "not every country has a point")
    p.need(p.scale("x").get("type") == "log" and p.scale("x").get("column") == "gdp_per_person_usd", "x isn't GDP on a log scale")
    p.need(p.scale("size").get("column") == "population", "size isn't population")
    p.need(p.scale("color").get("column") == "region", "color isn't region")


def best_products(p):
    totals = grouped("sales", ["product"], "revenue", sum)
    order = [k[0] for k in sorted(totals, key=totals.get, reverse=True)]
    p.shows(totals.values(), "totals")
    p.need("bar" in p.geoms() and "text" in p.geoms(), "no bars with numbers")
    p.need(p.across() == order, f"products are in the order {p.across()}, not {order}")
    best = totals[(order[0],)]
    p.need(order[0].rstrip("s").lower() in p.title().lower() and any(n in p.title().replace(",", "") for n in (f"{best:.0f}", f"{best:.1f}")), f"the title doesn't say {order[0]} and {best:.1f}")


def quarter_shares(p):
    totals = grouped("sales", ["quarter"], "revenue", sum)
    p.shows([float(r["revenue"]) / totals[(r["quarter"],)] for r in rows("sales")], "shares", 100)
    p.need("bar" in p.geoms() and p.across() == ["Q1", "Q2", "Q3", "Q4"], "no bar for each quarter in order")


def opinions(p):
    groups, both = defaultdict(int), defaultdict(int)
    for r in rows("survey"):
        groups[r["group"]] += 1
        both[r["group"], r["answer"]] += 1
    p.shows([n / groups[g] for (g, _), n in both.items()], "shares of each group", 100)
    order = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
    p.need(any(names in (order, order[::-1]) for names in (p.names("x"), p.names("y"), p.names("color"))), "answers aren't in order")


def summer(p):
    kept = [r for r in rows("visits") if "2024-06" <= r["day"][:7] <= "2024-08" and r["visits"] != ""]
    p.need("line" in p.geoms(), "no lines")
    p.need(p.report["rows"]["drawn"] == len(kept), f"{p.report['rows']['drawn']} rows are drawn, not the {len(kept)} of the summer")
    p.need(len(p.names("color")) == 3 or p.report.get("panels") == 3, "cities aren't apart")


def faster(p):
    p.need("trend" in p.geoms() and "point" in p.geoms(), "no runs with a trend")
    p.need(p.report["rows"]["drawn"] == 19, "not only the runs on Hills")
    p.need(p.scale("y").get("meaning") == "duration" or p.scale("y").get("type") == "duration", "times aren't read as times")
    p.need(p.scale("x").get("type") == "time", "x isn't dates")


def yearly(p):
    p.shows(grouped("warming", ["year"], "anomaly_c", statistics.mean).values(), "means of years")
    p.need(p.geoms() & {"line", "bar", "point"}, "no line or bars")


def trains(p):
    p.need(p.report.get("panels") == 3, "not one panel for each route")
    p.need("line" in p.geoms(), "no lines")
    columns = {s.get("column") for s in p.report["scales"]} | {v for layer in p.spec["layers"] for v in layer.get("aes", {}).values()}
    p.need({"actual", "forecast"} <= columns or p.spec.get("query"), "actual and forecast aren't both there")
    dashed = json.dumps(p.spec).lower()
    p.need("dash" in dashed, "the forecast isn't dashed")


REQUESTS = [
    ("relation", "penguins", "Do heavier penguins have longer flippers? Show every penguin, with a color for each species.", relation),
    ("by sex", "penguins", "Compare the average body mass of males and females for each species, with bars next to each other. Leave out penguins whose sex we don't know.", by_sex),
    ("dearest", "coffee", "Plot price against cupping score for all coffees, and write the farm's name at the three most expensive ones only.", dearest),
    ("commute", "commutes", "How long do people take by bike, car and transit? I want to see the spread, not just an average. Fastest typical trip first.", commute),
    ("wealth", "countries", "Life expectancy against GDP per person, bigger dots for bigger populations, colored by region. Put GDP on a log scale.", wealth),
    ("best products", "sales", "Total revenue of each product over the year, best first, with the number on each bar. The title should say which product earned the most and how much.", best_products),
    ("quarter shares", "sales", "What share of each quarter's revenue came from each product?", quarter_shares),
    ("opinions", "survey", "Compare how staff, students and visitors answered, in percent of each group, from strongly disagree to strongly agree.", opinions),
    ("summer", "visits", "Visits per city from June to August 2024 only, as lines.", summer),
    ("faster", "runs", "Am I getting faster on the Hills route? Show each run and the trend.", faster),
    ("yearly", "warming", "The average temperature anomaly of each year. The file has one row per month.", yearly),
    ("trains", "night-trains", "Passengers per month, a small panel for each route. The forecast should be a dashed line that is easy to tell from the real numbers.", trains),
]


def judge(check, entry):
    if "report" not in entry:
        return ["failed: " + entry.get("broken", entry["said"])[:300]]
    drawn = Drawn(entry)
    check(drawn)
    return drawn.wrong


def answers(tries):
    """The tries that count. A plot under another name is the agent looking at the data, and a file or folder that isn't
    there says nothing about bplot."""
    return [t for t in tries if (t["args"][0] == "check" or any(a.endswith("plot.png") for a in t["args"]))
            and not any(code in t["said"] for code in ('"cannot_read"', '"cannot_write"'))]


def tries_in(folder):
    return [json.loads(p.read_text()) for p in sorted(folder.glob("*.try"), key=lambda p: int(p.stem))]


def ask(request, run, args):
    name, file, words, check = request
    kept = f"{name.replace(' ', '-')}-{run}"
    if args.again:
        tries = tries_in(args.again / kept)
        return name, [judge(check, t) for t in answers(tries)], "" if tries else f"nothing is in {args.again / kept}", 0.0, {"kept tries": {}}
    if not args.purse.take():
        return None
    # An agent that is stopped doesn't say what it spent.
    spent = EACH
    try:
        result = hire(name, file, words, check, kept, args)
        spent = result[3]
        return result
    finally:
        args.purse.give_back(spent)


def hire(name, file, words, check, kept, args):
    with tempfile.TemporaryDirectory(prefix="plot-") as folder:
        work, tools, log = (Path(folder) / part for part in ("work", "bin", "log"))
        for part in (work, tools, log):
            part.mkdir()
        shutil.copy(ROOT / "examples" / f"{file}.csv", work / f"{file}.csv")
        (tools / "bplot").write_text(STAND_IN.replace("BINARY", repr(str(args.binary.resolve())), 1).replace("LOG", repr(str(log)), 1))
        (tools / "bplot").chmod(0o755)
        prompt = f"{words}\n\nThe data is {file}.csv. Draw it with the command bplot and save it as plot.png. You don't know bplot yet: read `bplot guide quick` first."
        command = ["claude", "-p", prompt, "--safe-mode", "--strict-mcp-config", "--no-session-persistence", "--output-format", "json", "--max-budget-usd", str(EACH),
                   "--tools", "Bash,Read,Write,Edit", "--allowedTools", "Bash(bplot *)", "Read(./**)", "Write(./**)", "Edit(./**)"]
        if args.model:
            command += ["--model", args.model]
        try:
            result = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=args.timeout, env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}"})
            answer = json.loads(result.stdout)
            answer = answer if isinstance(answer, dict) else answer[-1]
            problem = answer.get("result", "") if answer.get("is_error") else ""
        except (subprocess.TimeoutExpired, json.JSONDecodeError) as error:
            answer, problem = {}, f"the agent gave no answer: {type(error).__name__}"
        tries = answers(tries_in(log))
        if args.keep:
            shutil.copytree(log, args.keep / kept, dirs_exist_ok=True)
    return name, [judge(check, t) for t in tries], problem, answer.get("total_cost_usd", EACH), answer.get("modelUsage", {})


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--binary", type=Path, default=ROOT / "target/bplot")
    parser.add_argument("--budget", type=float, default=1.0, metavar="DOLLARS", help="stop before spending more, 1 if left out")
    parser.add_argument("--runs", type=int, default=1, help="agents for each request")
    parser.add_argument("-k", default="", metavar="TEXT", help="only requests with this in their name")
    parser.add_argument("--model", help="the model of claude if left out")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=240, help="seconds for each agent")
    parser.add_argument("--keep", type=Path, help="where to put each try with its picture")
    parser.add_argument("--again", type=Path, metavar="FOLDER", help="judge the tries in a folder of --keep again")
    args = parser.parse_args()
    if not args.again and not args.binary.exists():
        parser.error(f"there is no {args.binary}. CONTRIBUTING.md says how to build it")
    if not args.again and args.budget < EACH:
        parser.error(f"--budget must be at least {EACH}, the most that one agent can spend")
    todo = [(r, run) for run in range(args.runs) for r in REQUESTS if args.k in r[0]]
    if not args.again:
        random.shuffle(todo)
    args.purse = Purse(args.budget)
    first = second = last = lost = skipped = 0
    cost, models, tokens = 0.0, set(), defaultdict(int)
    with ThreadPoolExecutor(args.jobs) as pool:
        for done in pool.map(lambda t: ask(*t, args), todo):
            if done is None:
                skipped += 1
                continue
            name, tries, problem, spent, used = done
            cost, models = cost + spent, models | set(used)
            for usage in used.values():
                for kind in ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens"):
                    tokens[kind] += usage.get(kind, 0)
            # An agent that never ran says nothing about bplot.
            if problem and not tries:
                lost += 1
                print(f"NO RUN  {name}: {problem[:200]}", flush=True)
                continue
            good = [not wrong for wrong in tries]
            first, second, last = first + any(good[:1]), second + any(good[:2]), last + bool(good and good[-1])
            verdict = "first" if any(good[:1]) else "second" if any(good[:2]) else "later" if any(good) else "NEVER"
            print(f"{verdict:7} {name}, {len(tries)} tries", flush=True)
            for n, wrong in enumerate(tries[:2]):
                for w in wrong:
                    print(f"        try {n + 1}: {w}", flush=True)
    ran = len(todo) - lost - skipped
    print(f"\n{', '.join(sorted(models))}: {ran} requests, ${cost:.2f}")
    if skipped:
        print(f"{skipped} of {len(todo)} requests weren't asked, to stay within --budget {args.budget:g}")
    if any(tokens.values()):
        print("tokens: " + ", ".join(f"{what} {tokens[kind]:,}" for what, kind in [
            ("new", "inputTokens"), ("written to the cache", "cacheCreationInputTokens"), ("read from it", "cacheReadInputTokens"), ("answered", "outputTokens")]))
    if ran:
        print(f"right on the first try {first} ({first / ran:.0%}, goal 90%), within one fix {second} ({second / ran:.0%}, goal 98%), in the end {last} ({last / ran:.0%})")
        if ran < 30:
            print("fewer than 30 requests show what goes wrong, not how often")
    sys.exit(1 if lost else 0)


if __name__ == "__main__":
    main()
