# Study site

Static Vite site for this package. `build/project_data.py` writes `public/data.json` from the validated results only (it stops if `results/extension-validation.json` did not pass, if any of its input hashes changed, or if the clean rerun did not match) plus the 100 cohort requests in `build/cohort_prompts.json`. `build/check_projection.py` compares every field of `dist/data.json` back to `claims.json`, `results/extension/` and the saved requests.

- Install: `npm ci` (Node 22 or newer; `rollup` is pinned through `overrides` in `package.json`).
- Build: `npm run build` writes `dist/` with `index.html`, `404.html` and `data.json`. The base path comes from `SITE_BASE` (default `./`).
- Check the projection: `npm run check`.
- QA: `cd <professor-research>/toolkit/qa && node qa.mjs <pkg>`; config in `qa.config.json`.
- Export checker: `python3 tools/check_export.py <case-card.json>` from the package folder.

Design: `UI-SPEC.md` (direction, palette, type, layout), `palette.json` (declared contrast pairs), `design-entry.json` (registry entry), `UNSLOP_REVIEW.md` (design review). `src/base.css`, `src/prefs.ts`, `src/data.ts`, `src/export.ts` and `src/playback.ts` started from the toolkit's site starter.
