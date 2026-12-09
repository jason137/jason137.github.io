jason137.github.io
==================

Edit `index.md`, then run `./build/build.sh` to regenerate `index.html` (needs pandoc).
Sheet wording and which figures show on each PNG live in `build/sheets.md`; the same build redraws the sheets in the live repo (masked: no rules, lots or gate timing).
`index.html` is generated; don't edit it by hand. Layout and CSS live in `build/template.html`.

The Signal One-Pagers table and `sheets/*.png` are generated from the live repo (`results/sleeve_metrics.toml`, `plots/public/`: masked sheets, no IP) at build time.
Hand-written table fields (names, row order) live in `build/sleeves.toml`.

`kalman.md` is the Kalman filter write-up; the same build renders it to `kalman.html`, and `index.md` links to it under Notes.
`kalman/` is a self-contained Kalman filter toy (how the 10y-2y Treasury yield gap responds to the 10-year yield) with its own README and poetry environment; it is not part of the site build.
`trend.md` is a draft post (what the trend-following industry held in 2026, and what broke); `trend.html` is a local preview rendered by hand with the build's pandoc command. It is not yet in the build or linked from `index.md`. Its analysis is in `stagflation/` (see that folder's README and plan), whose main script runs on the private live repo.

Visitor analytics: Umami Cloud (US region, location) and Leadfeeder Lite (visiting firms), script tags in `build/template.html` `<head>`; dashboard at cloud.umami.is.
