# CV

My CV and portfolio page: https://heksaani.github.io/new_cv/

## Update it

Edit `cv.yml` and push to `main` (or edit it directly on github.com). GitHub Actions rebuilds the page and `cv.pdf`.

Pictures go in `static/images/`.

## Preview locally

```bash
uv run build.py
python3 -m http.server -d site
```

Then open http://localhost:8000. `cv.pdf` is only created on GitHub.

## How it works

`content.yml` (content) → `build.py` (checks and calculates) → `templates/index.html` (structure) + `static/style.css` (look) → `site/`
