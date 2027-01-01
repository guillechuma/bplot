# Contributing to bplot

Use Blood 0.0.30, which `workspace.blood` pins, to match [CI](.github/actions/blood/action.yml). Run commands from the repo root.
See [how the engine works](docs/architecture.md) before changing chart behavior.

## Build and test

```sh
blood pkg fetch
blood test
blood check
blood lint
blood build --release --lto thin bplot_cli.main -o target/bplot
python3 tools/test_help.py
python3 tools/test_contract.py
python3 tools/test_html.py  # Chrome or Chromium, or set CHROME
uv run --with jsonschema==4.25.1 python tools/test_suggestions.py
```

Linux needs lld for this build. The last check uses Python's jsonschema package only in development.
It validates recommendation responses and errors, then checks and renders each returned spec.
If the guide or gallery changes, rebuild and regenerate the affected files before the final test run.

- Keep file, terminal and SQL access in `cli/`. Keep computation and renderers in `lib/`.
  The optional [viewer](docs/viewer.md) has its own build and tests.
- Run `blood guide style` and `blood guide testing` for language conventions. Use
  `blood test -k 'part of a test name'` while iterating and `BLOOD_NO_VERDICT_CACHE=1 blood test` for a fresh run.
- Reproduce a bug with a small input. For numeric code, also test invariants such as translation of both
  samples or consistent grouping of equivalent values. Preserve computed probabilities for JSON consumers.
- When changing a response, update the schema, the agent skill and the response tests together.
  Keep version 1 fields and meanings stable. Document additive fields and plan a new version for breaking changes.
- Edit `cli/guide.blood` and schema keys at their source. Rebuild, then run `bash tools/update_guide.sh`.
  For deliberate rendering changes, run `bash tools/update_examples.sh`, inspect the affected images and
  review the diff. The tests compare the gallery PNGs and generated guide to their sources.
- The CLI contract suite replays each resolved gallery spec from a temporary directory. It compares
  SVG and PNG bytes, the journal PDF, warnings, layer statistics and row counts. The history fixture in `cli/fixtures/` freezes the
  first 81 first-parent snapshots through b0fbe01 so CI can use shallow clones. It counts lines of Blood
  in lib, cli and view, excluding manifests and font_data.blood, with *_tests.blood counted separately.
- Compare loading and shared-query memory with
  `python3 tools/bench_loading.py /path/to/old/bplot target/bplot` on the same host and Blood version.
  It verifies that the reports and SVGs agree before reporting times and peak memory.
- To see whether the tests notice bugs, run `python3 tools/plant_bugs.py`. It breaks one line at a time in a copy. A new
  rule about what a plot shows gets a planted bug there.
- To compare the speed and memory of two builds on Linux or macOS, run
  `python3 tools/bench.py /path/to/old/bplot target/bplot`. Build both with the same flags.
- To see what agents get wrong with only the guide, run `python3 tools/first_try.py -k relation --runs 3` with part of the
  name of a request. It starts agents with `claude`, which costs money, and stops before it spends $1. No change or release needs it.
  It is for something that agents struggled with. All 12 requests need `--budget 4`.
- The `gates` workflow plants the bugs on each push that changes the program, and compares its speed with the commit
  before the push.
- Decisions follow the [principles](.claude/skills/design-principles/SKILL.md) and
  [goals](.claude/skills/project-goals/SKILL.md), which are also skills for agents.

## Upgrade Blood

1. Run `blood update`, then read the upgrade guide that it names.
2. Run `blood toolchain use X.Y.Z` and `blood pkg update` in the repo root, and preview the migration with
   `blood rewrite --to X.Y.Z --from OLD`.
3. Set the same `toolchain` in `view/workspace.blood` and `tools/ui/package.blood`, then run `tools/view.sh lock`.
4. Set the version and checksums in `.github/actions/blood/action.yml`, and the version in this file, the README
   and `docs/design.md`.
5. Run the checks above and `tools/view.sh test`. The viewer has its own build, so `blood test` doesn't cover it.

## Release checklist

1. Confirm the CLI version in `cli/main.blood` agrees with the package versions in `cli/`, `lib/` and `view/`.
   In `CHANGELOG.md`, move what is under Unreleased to a section for the version, such as `## 0.4.1 - 2026-12-30`.
   Preview its release notes with `python3 tools/release_notes.py 0.4.1`. Run the checks above.
2. Run the tests and builds workflows on the release branch. Use `gh workflow run release.yml --ref BRANCH`
   to rehearse packaging without publishing. Check the three archives, installer, source commit and SHA-256 manifest.
   Check live reload in `bplot view` after an edit, pointer and keyboard tooltips in an HTML export,
   and page dimensions and legibility in a print PDF.
3. The macOS build tests its own archive on the same runner. Linux installer jobs use the packaged downloads
   on Ubuntu and Rocky Linux. Each smoke test installs into a temporary directory, suggests a chart, checks the
   spec and draws a PNG. A failure must be investigated before publishing.
4. After release approval, tag the exact tested commit with `v` followed by the version. The tag workflow verifies
   the version, packages and tests downloads, verifies the source commit and checksums, and creates the release
   with the notes from `CHANGELOG.md`. It stops before building if the version has none.
5. Verify the public installer in an empty directory with `BPLOT_INSTALL_DIR` set there. Check `bplot --version`
   and run the chart example from the README.

### When a hosted runner is unavailable

Inspect the job annotations and logs. A job that never acquired a runner has no test result. Retry failed jobs
on the same commit once capacity returns. Keep the tag fixed. Separate infrastructure failures from compiler,
test and packaging failures.

For a manually approved recovery, retain the workflow run URL, commit and original downloads bundle. Compare
`SOURCE_COMMIT.txt` and the run's head SHA against `git rev-parse 'TAG^{}'`. Run `sha256sum -c SHA256SUMS.txt`
or `shasum -a 256 -c SHA256SUMS.txt` inside the bundle. Verify every target has successful build and test
evidence. Run `sh tools/test_install.sh /path/to/downloads` on any target missing an installer check.
Keep the results with the release record. Never mix downloads from different commits. Check for an existing
release and an active publisher before using the verified bundle. Verify all public asset digests afterward.
