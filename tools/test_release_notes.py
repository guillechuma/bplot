"""Check that a release gets the notes of its own version, or none at all."""
import unittest

from release_notes import ROOT, notes, sections

LOG = """# Changelog

## Unreleased

## 1.10.0 - 2026-02-01

### Charts

```sh
## not a heading
### nor this
```

#### Detail

## 1.1.0

Old.

## 1.0.0

## 0.9.0

One.

## 0.9.0

Two.
"""


class Notes(unittest.TestCase):
    def test_one_section_with_its_headings_a_level_up(self):
        self.assertEqual(notes(LOG, "1.10.0"), "## Charts\n\n```sh\n## not a heading\n### nor this\n```\n\n### Detail")
        self.assertEqual(notes(LOG, "1.1.0"), "Old.")

    def test_a_missing_empty_or_repeated_section_is_an_error(self):
        for version in ("1.1", "2.0.0", "1.0.0", "0.9.0"):
            with self.assertRaises(ValueError, msg=version):
                notes(LOG, version)

    def test_every_version_in_the_changelog_has_notes(self):
        text = (ROOT / "CHANGELOG.md").read_text()
        versions = [heading.split()[0] for heading, _ in sections(text)]
        self.assertEqual(versions[0], "Unreleased")
        for version in versions[1:]:
            notes(text, version)


if __name__ == "__main__":
    unittest.main()
