# Study site

Live site: https://harsh23kashyap.github.io/iac-question-selection-replay/
Repository: https://github.com/Harsh23Kashyap/iac-question-selection-replay

Static Vite site for the Ambig-IaC question-selection study. It shows the 100-task result, paired differences, and an interactive case bench that replays questions and checks exported case cards.

- Install: `npm ci` (Node 22 or newer; `rollup` is pinned through `overrides` in `package.json`).
- Build: `npm run build` writes the checked-in projection to `dist/`. The base path comes from `SITE_BASE` (default `./`).
- Check the projection: `npm run check` compares the public data projection with the retained claims and validation outputs.
- Regenerate the projection: `npm run data` requires the private `results/extension-run.json` and other local run inputs. That file is not in this public checkout, so this command currently stops before writing new data.
- QA: `cd <professor-research>/toolkit/qa && node qa.mjs <pkg>`; config in `qa.config.json`.
- Export checker: `python3 tools/check_export.py <case-card.json>` from the package folder.

Design: `UI-SPEC.md` (direction, palette, type, layout), `palette.json` (declared contrast pairs), `design-entry.json` (registry entry), `UNSLOP_REVIEW.md` (design review). `src/base.css`, `src/prefs.ts`, `src/data.ts`, `src/export.ts` and `src/playback.ts` started from the toolkit's site starter.
