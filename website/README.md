# Study site

Static site for this package: the paper half, our extension, and the mask bench. The design is in UI-SPEC.md.

- `npm ci && npm run build` writes dist/ (index.html, 404.html, data.json). The build runs build/project_data.py first, which reads only validated results.
- `npm run check` compares dist/data.json back to claims.json and the run outputs.
- `python3 tools/check_export.py <file>` checks a comparison exported from the bench.
- Every number on the page is a claims.json display value or a structural number listed in claims-allow.txt.
