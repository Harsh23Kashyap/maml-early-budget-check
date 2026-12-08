# Site: MAML++ against MAML after 60 outer iterations

Static Vite site. `npm ci && npm run build` writes `dist/` with `index.html`, `404.html` and `data.json`; `build/project_data.py` builds the data only from validated results, and `npm run check` compares every projected field back. `tools/check_export.py <file>` checks a downloaded seed record against the data. The base path comes from `SITE_BASE`.
