#!/usr/bin/env bash
# Regenerate index.html from index.md. Usage: ./build/build.sh
set -euo pipefail
cd "$(dirname "$0")/.."
# 1. Redraw the masked sheets in the live repo from build/sheets.md (wording + which figures show).
cfg() { python3 -c "import os, tomllib; print(os.path.expanduser(tomllib.load(open('build/sleeves.toml', 'rb'))['$1']))"; }
LIVE="$(cfg live_root)"; PY="$(cfg live_python)"; SITE="$(pwd)"
(cd "$LIVE" && PYTHONPATH=.:scratch:scratch/tmp "$PY" scratch/public_sheets.py --text "$SITE/build/sheets.md")
# 2. Render the portfolio memo in the live repo (internal blocks stripped) and copy it here (local preview only:
#    portfolio.html is git-ignored and unlinked until the memo is final, user 11-26).
MEMO="$(cfg memo_stem)"
bash "$LIVE/docs/render.sh" "$MEMO"
cp "$LIVE/docs/$MEMO.html" "$(cfg memo_out)"
# 3. Table + page. Capture first so a failed table build stops here and leaves index.html untouched.
expanded="$(python3 build/prepare_index.py)"
printf '%s\n' "$expanded" | pandoc \
  -f markdown-tex_math_dollars-smart \
  -t html5 --standalone --columns=1000 \
  --template build/template.html \
  --lua-filter build/figure_link.lua \
  -o index.html
echo "wrote index.html"
# 4. Kalman filter write-up: same template, no table step. Figures come from kalman/run.py.
pandoc kalman.md \
  -f markdown-tex_math_dollars-smart \
  -t html5 --standalone --columns=1000 \
  --template build/template.html \
  --lua-filter build/figure_link.lua \
  -o kalman.html
echo "wrote kalman.html"
