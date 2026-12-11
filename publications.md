---
layout: default
title: Publications
permalink: /publications/
---

{% assign pubs = site.data.publications %}
{% assign total = pubs | size %}
{% assign years = pubs | map: "year" | uniq | sort | reverse %}
{% assign years_asc = years | reverse %}

{%- comment -%} Build-time sparkline: yearly counts, oldest to newest,
normalized to the 0-7 index scale of Unicode block bars. {%- endcomment -%}
{% assign min_count = 999999 %}
{% assign max_count = 0 %}
{% for year in years_asc %}
{% assign year_pubs = pubs | where: "year", year %}
{% assign n = year_pubs | size %}
{% if n < min_count %}{% assign min_count = n %}{% endif %}
{% if n > max_count %}{% assign max_count = n %}{% endif %}
{% endfor %}
{% capture bars %}
{%- for year in years_asc -%}
{%- assign year_pubs = pubs | where: "year", year -%}
{%- assign n = year_pubs | size -%}
{%- if max_count == min_count -%}
{%- assign idx = 7 -%}
{%- else -%}
{%- comment -%} round(norm/span*7) with integer math {%- endcomment -%}
{%- assign span = max_count | minus: min_count -%}
{%- assign norm = n | minus: min_count -%}
{%- assign scaled = norm | times: 14 -%}
{%- assign scaled = scaled | plus: span -%}
{%- assign scale2 = span | times: 2 -%}
{%- assign idx = scaled | divided_by: scale2 -%}
{%- endif -%}
{{ "▁▂▃▄▅▆▇█" | slice: idx, 1 }}
{%- endfor -%}
{% endcapture %}

<p>
{{ total }} works, as exported from
<a href="https://orcid.org/0000-0001-9325-6889">ORCID</a> (0000-0001-9325-6889);
citation metrics on
<a href="https://scholar.google.com/citations?user=7OA-cXkAAAAJ&amp;hl=en">Google Scholar</a>.
Full bibliography as BibTeX:
<a href="{{ site.baseurl }}/assets/orcid_all-works.bib" download>orcid_all-works.bib</a>.
</p>

<div class="pub-filter" id="pub-filter">
  <input type="search" id="pub-search" class="pub-filter-search"
         placeholder="Filter by title, author, venue…" autocomplete="off">
  <div class="pub-filter-types" role="group" aria-label="Filter by type">
    <span class="pub-filter-label">Filter:</span>
    <button type="button" class="pub-filter-btn is-active" data-type="all">All</button>
    <button type="button" class="pub-filter-btn" data-type="article">Articles</button>
    <button type="button" class="pub-filter-btn" data-type="conference">Abstracts</button>
    <button type="button" class="pub-filter-btn" data-type="dataset">Datasets</button>
    <span class="pub-filter-sep" aria-hidden="true">|</span>
    <span class="pub-filter-label">Years:</span>
    <button type="button" class="pub-filter-btn" id="pub-collapse-all">collapse</button>
    <button type="button" class="pub-filter-btn" id="pub-expand-all">expand</button>
  </div>
  <span class="pub-filter-count" id="pub-count"></span>
</div>

<p class="pub-sparkline-row">
  <span class="sparkline" id="pub-sparkline" role="img"
        aria-label="Yearly publication trend from {{ years_asc | first }} to {{ years_asc | last }}">{{ bars | strip }}</span>
  <span class="sparkline-legend">{{ years_asc | first }} → {{ years_asc | last }}</span>
</p>

{% for year in years %}
{% assign year_pubs = pubs | where: "year", year | sort: "month" | reverse %}

<details class="pub-year" id="year-{{ year }}" open>
  <summary>
    <h2>{{ year }} <small class="year-count">({{ year_pubs.size }})</small></h2>
  </summary>

<ul class="pub-list">
  {% for pub in year_pubs %}
  {% assign search = pub.title | downcase %}
  {% if pub.venue %}{% assign search = search | append: " " | append: pub.venue | downcase %}{% endif %}
  {% for a in pub.authors %}{% assign search = search | append: " " | append: a | downcase %}{% endfor %}
  <li data-type="{{ pub.type }}" data-year="{{ pub.year }}" data-search="{{ search | xml_escape }}">
    <span class="pub-title">{{ pub.title }}</span>
    {% if pub.type == "dataset" %}
    <span class="pub-badge pub-badge-dataset">dataset</span>
    {% elsif pub.type == "conference" %}
    <span class="pub-badge pub-badge-conf">abstract</span>
    {% elsif pub.type == "article" %}
    <span class="pub-badge pub-badge-article">article</span>
    {% endif %}
    <br>
    <span class="pub-meta">
      {% if pub.venue %}{{ pub.venue }}, {% endif %}{{ pub.year }}
      {% if pub.authors %} · {{ pub.authors.size }} authors{% endif %}
      {% if pub.doi %} · <a href="https://doi.org/{{ pub.doi }}">doi:{{ pub.doi }}</a>{% endif %}
    </span>
  </li>
  {% endfor %}
</ul>
</details>
{% endfor %}

<script>
(function () {
  var input = document.getElementById('pub-search');
  if (!input) return;
  var buttons = Array.prototype.slice.call(
    document.querySelectorAll('.pub-filter-btn[data-type]'));
  var items = Array.prototype.slice.call(
    document.querySelectorAll('.pub-list li'));
  var sections = Array.prototype.slice.call(
    document.querySelectorAll('.pub-year'));
  var count = document.getElementById('pub-count');
  var sparkline = document.getElementById('pub-sparkline');
  var defaultBars = sparkline ? sparkline.textContent : '';
  var defaultLabel = sparkline ? sparkline.getAttribute('aria-label') : '';
  var BARS = '▁▂▃▄▅▆▇█';
  var activeType = 'all';

  // Full year axis (oldest to newest), taken from the rendered items.
  var yearSet = {};
  items.forEach(function (li) { yearSet[li.dataset.year] = true; });
  var axis = Object.keys(yearSet).sort(function (a, b) { return a - b; });

  function drawSparkline() {
    if (!sparkline) return;
    var counts = {};
    axis.forEach(function (y) { counts[y] = 0; });
    items.forEach(function (li) {
      if (li.style.display !== 'none') counts[li.dataset.year]++;
    });
    var min = Infinity, max = -Infinity;
    axis.forEach(function (y) {
      if (counts[y] < min) min = counts[y];
      if (counts[y] > max) max = counts[y];
    });
    var bars = axis.map(function (y) {
      if (max === 0) return BARS[0];       // nothing visible: flat baseline
      var idx = max === min ? 7 : Math.round((counts[y] - min) / (max - min) * 7);
      return BARS[idx];
    }).join('');
    sparkline.textContent = bars;
  }

  function apply() {
    var q = input.value.trim().toLowerCase();
    var shown = 0;
    var filtering = q !== '' || activeType !== 'all';
    items.forEach(function (li) {
      var okType = activeType === 'all' || li.dataset.type === activeType;
      var okText = !q || li.dataset.search.indexOf(q) !== -1;
      var show = okType && okText;
      li.style.display = show ? '' : 'none';
      if (show) shown++;
    });
    count.textContent = shown === items.length ? '' : shown + ' / ' + items.length;

    // Sparkline follows the visible set; build-time bars cover no-JS/print.
    if (filtering) {
      drawSparkline();
      sparkline.setAttribute('aria-label',
        defaultLabel + ' (filtered, ' + shown + ' works)');
    } else {
      sparkline.textContent = defaultBars;
      sparkline.setAttribute('aria-label', defaultLabel);
    }

    // While filtering: hide empty years, auto-open years with matches.
    sections.forEach(function (section) {
      var visible = 0;
      section.querySelectorAll('.pub-list li').forEach(function (li) {
        if (li.style.display !== 'none') visible++;
      });
      if (filtering) {
        section.style.display = visible ? '' : 'none';
        section.open = visible > 0;
      } else {
        section.style.display = '';
      }
    });
  }

  input.addEventListener('input', apply);
  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeType = btn.dataset.type;
      buttons.forEach(function (b) {
        b.classList.toggle('is-active', b === btn);
      });
      apply();
    });
  });

  document.getElementById('pub-collapse-all')
    .addEventListener('click', function () {
      sections.forEach(function (s) { s.open = false; });
    });
  document.getElementById('pub-expand-all')
    .addEventListener('click', function () {
      sections.forEach(function (s) { s.open = true; });
    });
})();
</script>
