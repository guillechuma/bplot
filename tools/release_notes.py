"""Print the notes of one version from CHANGELOG.md, for the page of its release.

    python3 tools/release_notes.py [VERSION]

Without a version, it is the one in cli/package.blood. A version with no notes, or two sections, is an error, so that
a release can't go out without them. Headings go up a level, because the page has the version as its title.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def sections(text):
    """The heading and the lines of each `## ` section. Lines in code blocks aren't headings."""
    found, code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            code = not code
        if not code and line.startswith("## "):
            found.append((line[3:].strip(), []))
        elif found:
            found[-1][1].append(line[1:] if not code and line.startswith("###") else line)
    return found


def notes(text, version):
    ours = ["\n".join(lines).strip() for heading, lines in sections(text) if heading.split()[:1] == [version]]
    if len(ours) != 1:
        raise ValueError(f"CHANGELOG.md has {len(ours)} sections for {version}, and it needs one that starts with `## {version}`")
    if not ours[0]:
        raise ValueError(f"the section for {version} in CHANGELOG.md is empty")
    return ours[0]


def package_version():
    return re.search(r'version: "([^"]+)"', (ROOT / "cli/package.blood").read_text())[1]


if __name__ == "__main__":
    try:
        print(notes((ROOT / "CHANGELOG.md").read_text(), sys.argv[1] if len(sys.argv) > 1 else package_version()))
    except ValueError as problem:
        sys.exit(str(problem))
