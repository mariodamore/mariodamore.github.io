# Current Status

## NOW
- [ ] Review-round changes sit in the working tree, uncommitted: home-page figures,
      regenerated publication data (empty `doi`/`url` keys now dropped, so the
      Publications page no longer renders a dangling `doi:` link), heading
      hierarchy, CV acronyms and the reformatted selected-publications list
- [ ] Human review of ADR-001 (venue and type rules now live in `parse_bib.py`)

## NEXT
- [ ] Commit the review round, then re-stamp these files against the new HEAD with
      `python3 .ai/scripts/leansdd-check.py stamp`
- [ ] Refresh `orcid_all-works.bib` from ORCID and re-run `python3 parse_bib.py`
- [ ] Decide whether the two *Space Science Reviews* 2020 papers cited in `cv.md`
      should be added to ORCID: they are absent from the export, so the
      Publications page does not list them

## KNOWN_ISSUES
- Debt: 144 of 218 entries carry no DOI because the ORCID export has no `doi`
  field for them (mostly abstracts) — Impact: low (the page omits the DOI link
  rather than printing an empty one)
- Debt: `cv.md` "Selected publications" is hand-written while the same papers live
  in `_data/publications.yml` — Workaround: titles and venues were aligned on
  2026-12-11 — Impact: medium (they drift; one title was already truncated)
- Debt: `parse_bib.py` hardcodes absolute paths for the `.bib` input and the `.yml`
  output — Impact: low (breaks on any other checkout)
- Debt: Jekyll copies `Makefile`, `Dockerfile`, `parse_bib.py` and the `.bib` into
  `_site/` because only `exclude:` entries are kept out — Impact: low (harmless,
  but the repo layout is public)

_Last updated: 2026-12-11 @ (uncommitted)_
