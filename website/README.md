# website

Static site built with Vite and TypeScript from the data in results/ and claims.json.

- `npm ci`, then `npm run build` (runs build/project_data.py, then vite build into dist/).
- `npm run check`: build/check_projection.py compares the projected data back to results/extension/rows.jsonl and claims.json.
- `python3 tools/check_export.py <export.json>`: checks a JSON export from the seed bench against dist/data.json.
- Base path: environment variable SITE_BASE (default `./`).
- UI-SPEC.md holds the design; UNSLOP_REVIEW.md the design review.
