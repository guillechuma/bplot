"""Verify the agent contract with real CLI responses. Run from the repository root."""
from itertools import combinations
import csv
import json
from pathlib import Path
import subprocess
import tempfile

from jsonschema import Draft202012Validator

BINARY = Path("target/bplot").resolve()


def cli(*args, spec=None, status=0):
    result = subprocess.run(
        [BINARY, *args], input=json.dumps(spec) if spec else None,
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == status, (args, result.stderr, result.stdout[:500])
    return json.loads(result.stdout)


schema = cli("schema", "--suggest")
Draft202012Validator.check_schema(schema)
responses = Draft202012Validator(schema)
charts = Draft202012Validator(cli("schema"))
for recipe in cli("guide", "recipes", "--json"):
    file = f"examples/{recipe['name']}.json"
    charts.validate(json.loads(Path(file).read_text()))
    charts.validate(cli("check", file, "--resolved"))

for path in ["cli/fixtures/distributions.json"]:
    charts.validate(json.loads(Path(path).read_text()))
    charts.validate(cli("check", path, "--resolved"))

selections = 0
choices = 0


def verify(path, *args, status=0):
    global selections, choices
    result = cli("suggest", path, "--json", *args, status=status)
    responses.validate(result)
    if status:
        assert not result["ok"] and result["errors"]
        return result
    assert result["ok"] and result["version"] == 1
    selections += 1
    for option in [result["recommended"], *result["alternatives"]]:
        assert option["evidence"]["complete"] == result["complete"]
        charts.validate(option["spec"])
        for action in (["check", "-"], ["draw", "-", "-o", output]):
            report = cli(*action, spec=option["spec"])
            assert report["rows"]["drawn"] == result["complete"], (path, args, option["id"])
        choices += 1
    return result


with tempfile.TemporaryDirectory() as folder:
    output = Path(folder) / "preview.svg"
    for file in sorted(Path("examples").glob("*.csv")):
        with file.open(newline="") as stream:
            columns = next(csv.reader(stream))
        for name in columns:
            verify(file, "--x", name)
        for x, y in combinations(columns, 2):
            verify(file, "--x", x, "--y", y)

    fixture = Path(folder) / "test.csv"
    fixture.write_text("x,y,id\n1,1,a\n2,2,a\n1,3,\n")
    err = verify(fixture, "--x", "x", "--y", "y", "--group", "id", status=1)
    assert err["errors"][0]["code"] == "missing_group"
    verify(fixture, "--x", "x", "--y", "y", "--group", "id", "--query",
           "SELECT * FROM data WHERE id IS NOT NULL")
    verify(fixture, "--x", "missing", status=1)
    verify(fixture, "--x", "x", "--unknown-flag", status=2)
    fixture.write_text("x,y\n" + "1,2\n2,3\n" * 10)
    repeated = verify(fixture, "--x", "x", "--y", "y")["recommended"]
    assert repeated["reason_code"] == "repeated_pairs"
    assert repeated["evidence"]["distinct_pairs"] == 2
    fixture.write_text("x,y\n100000,100000\n" + "".join(f"{i},{i}\n" for i in range(1, 15)))
    dense = verify(fixture, "--x", "x", "--y", "y")
    assert dense["recommended"]["reason_code"] == "overplotting"
    assert dense["recommended"]["evidence"]["hidden_fraction"] > 0.3
    del dense["recommended"]["spec"]
    assert not responses.is_valid(dense)
    assert not responses.is_valid({"ok": False, "errors": []})

print(f"{selections} selections, {choices} specs checked and rendered, error fixtures passed.")
