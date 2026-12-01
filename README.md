# CV Template — single-page + ATS variant

A standalone, dependency-free CV with **dummy data** (all names, employers,
schools, clients, and links are fictional placeholders). Fork it, replace the
placeholders with your own content, and ship.

## Structure

- `index.html` — the formatted CV. **Single source of content.**
- `ats/index.html` — plain, ATS-friendly variant. **Generated — never hand-edit.**
- `build.py` — regenerates `ats/index.html` from `index.html`
- `ats_template.html` — shell the generator fills in
- `css/`, `assets/` — styles, favicon, avatar

## Edit & build

```bash
python3 build.py   # regenerates ats/index.html from index.html
```

No framework, no build step beyond that — deploy the folder to any static
host (Netlify, GitHub Pages, an nginx root, …).
