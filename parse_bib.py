#!/usr/bin/env python3
"""Convert ORCID BibTeX export into Jekyll _data/publications.yml."""
import html
import re
import sys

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
    doi = re.sub(r"\s+", "", doi)

    authors = [a.strip() for a in re.split(r"\s+and\s+", fields.get("author", "")) if a.strip()]

    journal = fields.get("journal", "")
    publisher = fields.get("publisher", "")

    # Type classification
    if (etype == "misc" or "figshare" in publisher.lower() or "zenodo" in publisher.lower()) and \
       not re.search(r"epsc|egu|lpi|doi\.org/10\.5194", doi, re.I):
        ptype = "dataset"
    elif journal:
        ptype = "article"
    elif re.search(r"epsc|egu|lpi|lunar|agu|cospar|dps|goldschmidt|meteoritical|gdsa|hyperspectral",
                   (title + " " + publisher + " " + fields.get("url", "")).lower()):
        ptype = "conference"
    else:
        ptype = "other"

    month = fields.get("month", "")
    month_num = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "july": 7,
                 "jul": 7, "aug": 8, "sept": 9, "sep": 9, "oct": 10, "nov": 11, "dec": 12
                 }.get(month.lower().strip(". "), 0)

    venue = journal or publisher or ""
    venue = re.sub(r"\s+", " ", venue).strip()

    return {
        "title": title,
        "year": int(re.sub(r"\D", "", fields["year"]) or 0),
        "month": month_num,
        "type": ptype,
        "doi": doi,
        "url": fields.get("url", ""),
        "venue": venue,
        "authors": authors,
    }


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
        k = e["doi"] or e["title"].lower()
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
