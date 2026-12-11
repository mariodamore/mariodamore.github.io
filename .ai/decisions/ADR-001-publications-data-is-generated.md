# ADR-001: Publications data is generated, venue rules live in the parser
- **Status:** Active
- **Date:** 2026-12-11
- **Scope:** parse_bib.py, _data/publications.yml, publications.md
- **Author:** session 2026-12-11 (review round)

## Context
A reviewer could not tell where the work had been published. The Publications page
showed `Copernicus GmbH`, `Wiley`, `Elsevier`, `IEEE` and `SPIE` — publishers, not
venues — one entry had no venue at all, three titles carried unresolved BibTeX
(`...Planetary SciencetextemdashUse Case...`), and about 150 conference abstracts
carried an `article` badge because the ORCID export puts the proceedings name in
the `journal` field. 327 author strings still had `{'}Amore`-style escapes.

## Decision
`_data/publications.yml` stays a generated file. Venue and type are derived by
rules in `parse_bib.py`, not by edits to the YAML: a DOI-prefix table resolves the
venues ORCID reports as a bare publisher name, and a venue-pattern list decides
article versus conference. Fixing a wrong venue means fixing the parser and
regenerating.

## Resulting Specification
- `venue` is never a bare publisher name: `PUBLISHER_ONLY` routes those to
  `venue_from_doi`, and `resolve_venue` falls back to the publisher only when
  nothing better exists.
- Copernicus DOIs map to the conference and year they encode:
  `10.5194/epsc-dpsYYYY` to `EPSC-DPS Joint Meeting YYYY`,
  `10.5194/epscYYYY` to `European Planetary Science Congress YYYY`,
  `10.5194/egusphere-eguYY(YY)` to `EGU General Assembly YYYY`.
- `10.1117/*` maps to `Proceedings of SPIE`; `10.22541/essoar*` and
  `10.1002/essoar*` to `ESS Open Archive (preprint)`; the four cases no rule
  covers are listed in `DOI_VENUE`.
- `type` is `dataset` for figshare/zenodo/`@misc`, `other` for preprints,
  `conference` when the resolved venue matches `CONFERENCE_VENUE`, else `article`.
- `de_bibtex` leaves no `{`, `}`, `$`, backslash or `textemdash` in any title or
  author name.

## Alternatives Considered
- Hand-edit the YAML: rejected, the next ORCID export would erase every fix.
- Query Crossref during the build: rejected, a GitHub Pages build must stay
  offline and deterministic.

## Consequences
- Positive: a wrong venue is one regex away and the fix survives the next export.
- Negative: an unusual venue needs a parser change plus a regeneration rather than
  an edit, and the DOI rules encode publisher knowledge a human must revisit if a
  prefix ever stops meaning what it means today.

## Verification
- [x] `python3 parse_bib.py` → prints `parsed 222, unique 218`, no traceback
- [x] `python3 -c "import yaml,re; p=yaml.safe_load(open('_data/publications.yml')); bad=[x for x in p if not x['venue'] or re.search(r'[{}$\\\\]|textemdash', x['venue']+x['title']+' '.join(x['authors']))]; print(len(bad))"` → prints `0`
- [x] `make build-site` → `done in ... seconds` with no error lines
