# mariodamore.github.io

Personal academic site for Mario D'Amore on GitHub Pages: publications, projects
and a short CV, built with Jekyll from an ORCID bibliography export.

## What this repo is

Four hand-written pages (`index.md`, `projects.md`, `publications.md`, `cv.md`),
one stylesheet (`css/style.scss`) and one shared layout (`_layouts/default.html`),
plus one generated data file (`_data/publications.yml`).

The bibliography is the interesting part. `orcid_all-works.bib` is exported from
ORCID by hand, and `parse_bib.py` turns it into the YAML the Publications page
renders: venue names, article/abstract/dataset types, DOIs, author lists.

## Files at a glance

| Path | What it is |
|---|---|
| `index.md` | Home page: intro, figures, links |
| `projects.md` | Tools and teaching material, one `h3` per repository |
| `publications.md` | Filterable list grouped by year, rendered from `_data/publications.yml` |
| `cv.md` | Short CV: experience, education, selected publications |
| `css/style.scss` | The only stylesheet: light/dark/auto themes, publications list, print |
| `_layouts/default.html` | Masthead, theme switch, page shell |
| `parse_bib.py` | ORCID BibTeX -> `_data/publications.yml`. Run it; never hand-edit the YAML |
| `orcid_all-works.bib` | Hand-refreshed ORCID export (input) |
| `assets/img/` | Figures copied from the healpyxel / mertisreader repos |
| `Makefile`, `Dockerfile` | Containerised Jekyll 3.9 build (`make build-site`, `make up`) |

## How to work on it

`make up` serves the site at http://localhost:4000 and `make build-site` builds
`_site/` the way GitHub Pages would. Both run the `jekyll-mariodamore` podman
image, so nothing needs to be installed locally.
