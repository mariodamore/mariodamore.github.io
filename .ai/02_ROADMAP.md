# Roadmap

## Current Phase: Review round — legibility for an outside reader
**Goal:** a reviewer who does not work in Italian planetary science can see the
work, tell where each paper was published, and find the person behind it.
**Target date:** 2026-12-18 (inferred — confirm)
### In scope
- Figures with captions on the home page
- Real venue names and correct article/abstract badges on the Publications page
- A heading hierarchy that separates sections from entries (`css/style.scss`)
- Acronyms spelled out for a non-Italian reader (CNR, INAF, IFSI, DLR, PFS)
- Personal links (ORCID, Google Scholar) where they belong, not on the home page
### Out of scope
- Full-text search over publications
- A new theme, or any framework
- Automating the ORCID export

## Upcoming Phases
- ORCID refresh — re-export `orcid_all-works.bib`, re-run `parse_bib.py`
- Projects page figures — reuse the home page `.figure-gallery` treatment

## Completed Phases
- Sparkline follows the active publication filters — completed 2026-12-10
- Print stylesheet — completed 2026-12-10
- Yearly publication sparkline at build time — completed 2026-12-10
- Containerised build with podman — completed 2026-12-09

_Last updated: 2026-12-11 @ (uncommitted)_
