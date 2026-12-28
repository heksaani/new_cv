# /// script
# requires-python = ">=3.12"
# dependencies = ["jinja2", "markdown", "pyyaml"]
# ///
"""Build the CV page: cv.yml + templates/index.html -> site/index.html"""

import logging
import shutil
import sys
from datetime import date
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

ROOT = Path(__file__).parent
SITE = ROOT / "site"
TODAY = date.today()
# MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
REQUIRED = {
    "experience": ["title", "place", "start"],
    "projects": ["title", "year", "text"],
    "education": ["title", "place", "start"],
    "skills": ["group", "items"],
}

log = logging.getLogger("build")


def check(cv):
    problems = []
    for section, fields in REQUIRED.items():
        for number, entry in enumerate(cv.get(section) or [], start=1):
            name = entry.get("title") or entry.get("group") or f"entry {number}"
            problems += [f"{section}: '{name}' has no '{f}'" for f in fields if not entry.get(f)]
            image = entry.get("image")
            if image and not (ROOT / "static" / image).exists():
                problems.append(f"{section}: '{name}' uses a missing image, static/{image}")
    return problems


def to_years(value, is_end=False):
    """'2025-07' -> 2025.5, so that dates can be placed on a number line."""
    if value is None:
        return TODAY.year + TODAY.month / 12
    year, _, month = str(value).partition("-")
    if not month:
        return int(year) + 0.5
    return int(year) + (int(month) - (0 if is_end else 1)) / 12


def format_date(value):
    year, _, month = str(value).partition("-")
    return f"{MONTHS[int(month) - 1]} {year}" if month else year


def add_timeline(entries, first, last):
    for entry in entries:
        start = to_years(entry["start"])
        end = min(to_years(entry.get("end"), is_end=True), last)
        entry["left"] = round(100 * (start - first) / (last - first), 2)
        entry["width"] = round(100 * (end - start) / (last - first), 2)
        end_text = format_date(entry["end"]) if entry.get("end") else "present"
        entry.setdefault("dates", f"{format_date(entry['start'])} – {end_text}")


def inline_markdown(text):
    html = markdown.markdown(str(text).strip())
    return Markup(html.removeprefix("<p>").removesuffix("</p>"))


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cv = yaml.safe_load((ROOT / "content.yml").read_text(encoding="utf-8"))

    problems = check(cv)
    if problems:
        for problem in problems:
            log.error("content.yml: %s", problem)
        sys.exit(1)

    dated = cv["experience"] + cv["education"]
    first = min(int(to_years(e["start"])) for e in dated)
    last = to_years(None)
    add_timeline(dated, first, last)
    years = [
        (y, round(100 * (y - first) / (last - first), 2)) for y in range(first, TODAY.year + 1)
    ]
    years = [(y, left) for y, left in years if left < 92]  # a later label would not fit

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["md"] = inline_markdown
    html = env.get_template("index.html").render(cv=cv, years=years, updated=TODAY)

    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(ROOT / "static", SITE)
    (SITE / "index.html").write_text(html, encoding="utf-8")
    log.info("Built %s", SITE / "index.html")


if __name__ == "__main__":
    main()
