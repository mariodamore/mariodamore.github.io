# Decision Index

> Agents act on this table (Tier 1) and **do not open ADR files** unless a summary is not
> enough (e.g. a waiver in force) or you are implementing an ADR's behavior. ADRs are human
> deep-dives. Keep one row per decision; archive superseded rows.

| ADR | Title | Status | Scope | Date | Summary (what + key consequence) |
|---|---|---|---|---|---|
| ADR-001 | Publications data is generated, venue rules live in the parser | Active | parse_bib.py, _data/publications.yml, publications.md | 2026-12-11 | Venue and type are derived by DOI-prefix and venue-pattern rules in `parse_bib.py`; `_data/publications.yml` is never hand-edited, so a wrong venue is fixed in the parser and regenerated |

_Last updated: 2026-12-11 @ (uncommitted)_
