# website

The study's one-page site with the seed bench. Static copy in index.html and 404.html; behaviour in src/ (TypeScript); styles in src/base.css and src/site.css. UI-SPEC.md is the design spec, palette.json the colour pairs, UNSLOP_REVIEW.md the design review.

- build/project_data.py writes public/data.json from the validated raw results and stops if a validated input hash changed.
- build/check_projection.py compares every projected value in dist/data.json with the raw files and claims.json.
- tools/check_export.py checks a case file exported from the bench against the raw results it cites.

From this folder:

```
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` binds 127.0.0.1. `SITE_BASE` sets the base path (default `./`). The export checker runs from the package folder: `python3 -B website/tools/check_export.py <case.json>`.
