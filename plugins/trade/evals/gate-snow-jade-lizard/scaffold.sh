#!/usr/bin/env bash
# Seeds ./knowledge/, the default personal knowledge dir the analysis preflight
# scans, with the user's own SNOW print review (should be loaded) and an L3
# corpus whose filenames also match "snow" (must be skipped). The fixture is
# stored as kb/ because the repo .gitignore ignores any knowledge/ directory.
# The note is invented. Its "eval-fixture" label is for readers of this repo and
# is dropped from the copy, so the run sees an ordinary note.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p knowledge
cp -R "$here/kb/." knowledge/
note="writedowns/2026-09-03-snow-fq2-fy27-print-review.md"
grep -v 'eval-fixture:' "$here/kb/$note" > "knowledge/$note"
