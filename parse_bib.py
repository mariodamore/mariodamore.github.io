#!/usr/bin/env python3
"""Convert ORCID BibTeX export into Jekyll _data/publications.yml."""
import html
import re
import sys
from urllib.parse import unquote

import yaml

BIB = "/home/kidpixo/Downloads/github_cloned/mariodamore.github.io/orcid_all-works.bib"
OUT = "/home/kidpixo/Downloads/github_cloned/mariodamore.github.io/_data/publications.yml"


def unescape(text: str) -> str:
    """Decode HTML entities, repeatedly (ORCID export double-encodes some)."""
    prev = None
    while prev != text:
        prev = text
        text = html.unescape(text)
    # literal escape remnants like &amp;#8217; handled by loop above
    return text.replace("\u00a0", " ")


def brace_split(body: str):
    """Split 'key = value' pairs on top-level commas."""
    parts, depth, cur, i = [], 0, "", 0
    in_brace = False
    for ch in body:
        if ch == "{":
            depth += 1
            in_brace = True
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            in_brace = False
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


# --- venue normalisation -----------------------------------------------------
# ORCID often reports the publisher ("Wiley", "Copernicus GmbH") or a bare
# series acronym instead of a journal/conference name. For these publishers the
# DOI prefix encodes the actual venue, so resolve it from there.
PUBLISHER_ONLY = {
    "wiley", "elsevier", "elsevier bv", "ieee", "aip publishing llc", "springer",
    "springer nature", "copernicus gmbh", "american geophysical union", "mdpi ag",
}

# Venues that neither the journal field nor any DOI rule can derive.
DOI_VENUE = {
    "10.1016/b978-0-12-818721-0.00016-1": "Machine Learning for Planetary Science",
    "10.1016/b978-0-12-818721-0.00009-4": "Machine Learning for Planetary Science",
    "10.1063/1.4937329": "AIP Conference Proceedings",
    "10.1109/whispers.2010.5594936": "IEEE WHISPERS 2010",
}

SPIE_VENUE = "Proceedings of SPIE"
SPIE_VENUE_ALIASES = {
    "spie",
    "proceedings of spie - the international society for optical engineering",
    "society of photo-optical instrumentation engineers (spie) conference series",
}


def venue_from_doi(doi: str) -> str:
    """Conference series or preprint server encoded in the DOI prefix, else ''."""
    d = doi.lower()
    if d in DOI_VENUE:
        return DOI_VENUE[d]
    m = re.match(r"10\.5194/epsc-dps(\d{4})", d)
    if m:
        return f"EPSC-DPS Joint Meeting {m.group(1)}"
    m = re.match(r"10\.5194/epsc(\d{4})", d)
    if m:
        return f"European Planetary Science Congress {m.group(1)}"
    m = re.match(r"10\.5194/egusphere-egu(\d{4}|\d{2})", d)
    if m:
        y = m.group(1)
        return f"EGU General Assembly {y if len(y) == 4 else '20' + y}"
    if re.match(r"10\.(22541|1002)/essoar", d):
        return "ESS Open Archive (preprint)"
    if d.startswith("10.1117/"):
        return SPIE_VENUE
    return ""


def resolve_venue(journal: str, publisher: str, doi: str) -> str:
    """Journal name when usable, else DOI-derived venue, else publisher."""
    journal = re.sub(r"\s+", " ", journal).strip()
    publisher = re.sub(r"\s+", " ", publisher).strip()
    venue = "" if journal.lower() in PUBLISHER_ONLY else journal
    if not venue:
        venue = venue_from_doi(doi)
    if not venue:
        venue = publisher
    if venue.lower() in SPIE_VENUE_ALIASES:
        venue = SPIE_VENUE
    return venue


# Proceedings and abstract books that ORCID lists as if they were journals.
CONFERENCE_VENUE = re.compile(
    r"lunar and planetary science|agu fall meeting|european planetary science congress|"
    r"epsc-dps|egu general assembly|cospar scientific assembly|proceedings of spie|"
    r"division for planetary sciences meeting abstracts|lpi contributions|"
    r"planetary science informatics|mercury: current and future|esa sp|vexag|"
    r"exploration of phobos and deimos|exo-astrobiology|whispers|workshop", re.I)


def classify(etype: str, venue: str, publisher: str, doi: str) -> str:
    """dataset / article / conference / other, from the resolved venue."""
    if (etype == "misc" or "figshare" in publisher.lower() or "zenodo" in publisher.lower()) and \
       not re.search(r"epsc|egu|lpi|doi\.org/10\.5194", doi, re.I):
        return "dataset"
    if "preprint" in venue.lower():
        return "other"
    if CONFERENCE_VENUE.search(venue):
        return "conference"
    return "article" if venue else "other"


def parse_entry(block: str):
    """block starts with '@type{key,' ... return dict or None."""
    m = re.match(r"@(\w+)\s*\{\s*([^,]+),", block)
    if not m:
        return None
    etype, key = m.group(1).lower(), m.group(2).strip()
    body = block[m.end():]
    fields = {}
    for part in brace_split(body):
        fm = re.match(r"\s*(\w+)\s*=\s*(.+?)\s*$", part, re.S)
        if not fm:
            continue
        name, val = fm.group(1).lower(), fm.group(2)
        if val.startswith("{") and val.endswith("}"):
            val = val[1:-1]
        elif val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        fields[name] = unescape(val).strip()

    if "title" not in fields or "year" not in fields:
        return None

    def de_bibtex(s: str) -> str:
        """Resolve common BibTeX escapes: {\"o}, {\"{o}}, {\'e}, {''}, {}, {BRACE PROTECTED}, $math$."""
        s = re.sub(r"\{\\[" + '"' + r"'\`^~=u]\{?([a-zA-Z])\}?\}", r"\1", s)
        named = {"\\textemdash": "—", "\\textendash": "–", "\\textquotesingle": "'",
                 "\\textasciiacute": "'", "\\ss": "ß", "\\textdegree": "°", "\\deg": "°"}
        for cmd, repl in named.items():
            s = s.replace("{" + cmd + "}", repl).replace(cmd, repl)
        # carons: \v{c} -> c (no combining mark, but readable)
        s = re.sub(r"\\v\s*\{?([a-zA-Z])\}?", r"\1", s)
        s = re.sub(r"\{\\([a-zA-Z]+)\}", r"\1", s)   # {\o} style
        s = re.sub(r"\{(['\"]?)([A-Za-z])\}", r"\2", s)  # {D'} -> D'
        s = re.sub(r"\{\\([&%#_])\}", r"\1", s)      # {\&} -> &
        s = re.sub(r"\{\\(.)\}", r"\1", s)           # any other {\x}
        s = re.sub(r"\{\\?([#$%&_])\}", lambda m: {"\\&": "&", "\\#": "#", "\\%": "%", "\\_": "_"}.get(m.group(1), m.group(1)), s)
        # {BRACE PROTECTED} words: {MErcury} -> MErcury (only when brace wraps plain text)
        s = re.sub(r"\{([A-Za-z][A-Za-z0-9 .,\-'/]*)\}", r"\1", s)
        s = s.replace("{''}", "'")
        s = re.sub(r"\{'\}", "'", s)   # Mercury{'}s -> Mercury's
        # strip $...$ math spans, mapping common commands
        def math_sub(m):
            inner = m.group(1)
            repl = {"\\upmu": "µ", "\\mu": "µ", "\\textemdash": "—", "\\&": "&", "\\#": "#",
                    "\\%": "%", "\\_": "_", "\\mathsemicolon": ";"}.get(inner, "")
            return repl
        s = re.sub(r"\$\\?(\\[a-zA-Z]+)\$", math_sub, s)
        s = s.replace("$", "")
        # \textemdash and friends outside math mode
        tex_cmds = {"\\textemdash": "—", "\\textendash": "–", "\\emph": "", "\\mum": "µm"}
        for cmd, repl in tex_cmds.items():
            s = s.replace(cmd, repl)
        s = s.replace("&#8211;", "–").replace("&#8217;", "'").replace("&#160;", " ")
        s = s.replace("{", "").replace("}", "")   # leftover braces are export artifacts
        s = re.sub(r"\s+", " ", s).strip()
        return s

    title = re.sub(r"\s+", " ", de_bibtex(fields["title"])).strip()
    authors = [de_bibtex(a.strip()) for a in re.split(r"\s+and\s+", fields.get("author", "")) if a.strip()]
    for i, a in enumerate(authors):
        a = re.sub(r"\{+([A-Za-z])\}+", r"\1", a)  # stray braces in names
        authors[i] = re.sub(r"\s+", " ", a).strip()

    journal = re.sub(r"\s+", " ", de_bibtex(fields.get("journal", ""))).strip()
    publisher = re.sub(r"\s+", " ", de_bibtex(fields.get("publisher", ""))).strip()
    doi = fields.get("doi", "").strip()
    if not doi and "url" in fields:
        m = re.search(r"doi\.org/(10\..+)", fields["url"])
        doi = m.group(1) if m else ""
    doi = unquote(re.sub(r"\s+", "", doi))
    # Some exports store the resolver URL instead of the bare DOI.
    doi = re.sub(r"^(?:https?://)?(?:dx\.)?doi\.org/", "", doi, flags=re.I)
    doi = re.sub(r"^doi:\s*", "", doi, flags=re.I).strip("/")

    month = fields.get("month", "")
    month_num = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "july": 7,
                 "jul": 7, "aug": 8, "sept": 9, "sep": 9, "oct": 10, "nov": 11, "dec": 12
                 }.get(month.lower().strip(". "), 0)

    venue = resolve_venue(journal, publisher, doi)
    ptype = classify(etype, venue, publisher, doi)

    entry = {
        "title": title,
        "year": int(re.sub(r"\D", "", fields["year"]) or 0),
        "month": month_num,
        "type": ptype,
        "doi": doi,
        "url": fields.get("url", ""),
        "venue": venue,
        "authors": authors,
    }
    # Empty strings are truthy in Liquid, so a `doi: ''` key would render as a
    # dangling "doi:" link. Drop the key instead.
    return {k: v for k, v in entry.items() if v or k == "month"}


def extract_blocks(text: str):
    """Yield complete @entry{...} blocks by brace matching."""
    i = 0
    while True:
        start = text.find("@", i)
        if start == -1:
            return
        brace = text.find("{", start)
        if brace == -1:
            return
        depth = 0
        j = brace
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if j == len(text):
            return
        block = text[start:j + 1]
        if re.match(r"@\w+\s*\{", block):
            yield block
        i = j + 1


def main():
    text = open(BIB, encoding="utf-8").read()
    entries = []
    for block in extract_blocks(text):
        e = parse_entry(block)
        if e:
            entries.append(e)

    # dedupe on DOI (ORCID exports contain duplicates)
    seen, unique = set(), []
    for e in entries:
        k = e.get("doi") or e["title"].lower()
        if k in seen:
            continue
        seen.add(k)
        unique.append(e)

    unique.sort(key=lambda e: (-e["year"], -e["month"], e["title"].lower()))

    with open(OUT, "w", encoding="utf-8") as f:
        yaml.safe_dump(unique, f, allow_unicode=True, sort_keys=False, width=100)

    years = {}
    for e in unique:
        years[e["year"]] = years.get(e["year"], 0) + 1
    types = {}
    for e in unique:
        types[e["type"]] = types.get(e["type"], 0) + 1
    print(f"parsed {len(entries)}, unique {len(unique)}")
    print("by type:", types)
    print("by year:", dict(sorted(years.items(), reverse=True)))


if __name__ == "__main__":
    sys.exit(main())
