"""Render a paper-hypothesis export as a standalone HTML report."""

import argparse
import json
from collections import Counter
from html import escape
from pathlib import Path
from string import Template

ORIGINS = ("explicit", "synthesized")
UNMAPPED_SECTION = "unmapped"
EMPTY_REASONS = {
    "no_source_content": "No source text was selected for extraction.",
    "incomplete_source_coverage": "No hypotheses were produced from the available selection.",
    "no_accepted_propositions": "No proposition passed the extraction and construction filters.",
}
REJECTION_REASONS = {
    "not_attributed_to_paper": "The candidate was not attributed to the paper’s contribution.",
    "kind_not_allowed": "The proposition kind was excluded by the run settings.",
    "synthesis_disabled": "The run settings disallowed synthesized propositions.",
    "missing_testable_outcome": "The candidate had no recorded expected outcome.",
    "missing_claim_links": "The run required a claim link and the candidate had none.",
}


def escape_text(value):
    return escape(str(value))


def label(value):
    return str(value).replace("_", " ").capitalize()


def facts(rows):
    fields = "".join(
        f"<dt>{escape_text(name)}</dt><dd>{escape_text(value)}</dd>"
        for name, value in rows
        if value is not None and value != ""
    )
    return f'<dl class="facts">{fields}</dl>' if fields else ""


def disclosure(title, content):
    return f"<details><summary>{escape_text(title)}</summary><div class='details-body'>{content}</div></details>"


def bullets(values):
    return "<ul>" + "".join(f"<li>{escape_text(value)}</li>" for value in values) + "</ul>"


def render_assessment(decision, content):
    return (
        '<div class="assessment"><dl class="assessment-status">'
        f"<div><dt>Extraction decision</dt><dd>{escape_text(decision)}</dd></div>"
        "<div><dt>Scientific validation</dt><dd>Not assessed</dd></div></dl>"
        f"{content}</div>"
    )


def render_proposition_assessments(members):
    panels = []
    for member in members:
        operationalization = member.get("operationalization") or {}
        attribution = member.get("attribution") or {}
        heading = f"<h3>{escape_text(member['proposition_id'])}</h3>" if len(members) > 1 else ""
        fields = facts(
            [
                ("Expected results", member.get("expected_outcome") or "Not specified"),
                ("Metric", operationalization.get("metric") or "Not specified"),
                ("Acceptance criterion", operationalization.get("acceptance_criterion")),
                ("Reason", attribution.get("rationale") or "No rationale recorded"),
            ]
        )
        panels.append(f'<div class="proposition-results">{heading}{fields}</div>')
    return "".join(panels)


def read_optional_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def load_claim_texts(propositions, input_dir):
    sources = {link["source_artifact"] for item in propositions for link in item.get("claim_links", [])}
    texts = {}
    for source in sources:
        path = Path(source)
        records = read_optional_json(input_dir / path)
        if records is None and not path.is_absolute():
            records = read_optional_json(path)
        if isinstance(records, dict):
            records = records.get("claims", records.get("result"))
        if not isinstance(records, list):
            continue
        for record in records:
            if not isinstance(record, dict) or not isinstance(record.get("claim_id"), str):
                continue
            statement = record.get("claim")
            if not isinstance(statement, str) or not statement.strip():
                statement = record.get("original_text")
            if isinstance(statement, str) and statement.strip():
                texts[source, record["claim_id"]] = statement
    return texts


def render_claim_context(links, claim_texts):
    if not links:
        return ""
    rows = []
    for link in links:
        claim_id = link["claim_id"]
        source = link["source_artifact"]
        provenance = f"{claim_id} · {', '.join(link['node_ids'])} · {source}"
        text = claim_texts.get((source, claim_id))
        statement = f'<div class="claim-text" dir="auto">{escape_text(text)}</div>' if text else ""
        rows.append(f'<li>{statement}<div class="claim-provenance">{escape_text(provenance)}</div></li>')
    return disclosure(f"Claim context ({len(links)})", '<ul class="claim-list">' + "".join(rows) + "</ul>")


def render_proposition(proposition, claim_texts, *, show_statement):
    statement = (
        f'<p class="member-statement" dir="auto">{escape_text(proposition["statement"])}</p>' if show_statement else ""
    )
    operationalization = proposition.get("operationalization") or {}
    attribution = proposition.get("attribution") or {}
    details = facts(
        [
            ("Subject", proposition.get("subject")),
            ("Mechanism", proposition.get("mechanism")),
            ("Comparator", proposition.get("comparator")),
            ("Conditions", " · ".join(proposition.get("conditions", []))),
            ("Attribution", label(attribution["relation"]) if attribution else None),
            ("Missing details", " · ".join(operationalization.get("missing_details", []))),
        ]
    )
    spans = []
    for span in proposition.get("source_spans", []):
        location = f"{span['node_id']} · {span['field']} · [{span['start']}, {span['end']})"
        if span.get("offsets_resolved"):
            location += " · offsets repaired"
        spans.append(
            f'<figure><figcaption>{escape_text(location)}</figcaption><blockquote dir="auto">{escape_text(span["quote"])}</blockquote></figure>'
        )
    evidence = "<h4>Source excerpts</h4>" + "".join(spans) if spans else ""
    synthesis = proposition.get("claim_synthesis")
    if synthesis:
        evidence += "<h4>Claim synthesis</h4>" + facts(
            [("Idea", synthesis["idea"])]
            + [(premise["claim_id"], premise["quote"]) for premise in synthesis["premises"]]
        )
    context = render_claim_context(proposition.get("claim_links", []), claim_texts)
    heading = f"{proposition['proposition_id']} · {label(proposition['kind'])} · {label(proposition['origin'])}"
    return (
        f'<section class="proposition"><h3>{escape_text(heading)}</h3>{statement}{details}{evidence}{context}</section>'
    )


def render_hypothesis(hypothesis, proposition_index, claim_texts, sections_by_node, section_titles):
    members = hypothesis.get("subhypotheses") or [
        proposition_index[proposition_id] for proposition_id in hypothesis["proposition_ids"]
    ]
    kinds = sorted({member["kind"] for member in members})
    origin = hypothesis["origin"]
    ident = hypothesis["hypothesis_id"]
    composition = hypothesis.get("composition")
    grouping = {"all_of": "All of", "any_of": "Any of"}.get(composition)
    cited_sections = {
        section_id
        for member in members
        for span in member.get("source_spans", [])
        for section_id in sections_by_node.get(span["node_id"], [])
    }
    section_ids = [section_id for section_id in section_titles if section_id in cited_sections] or [UNMAPPED_SECTION]
    source_sections = " · ".join(section_titles[section_id] for section_id in section_ids)
    summary = (
        f"Proposition and evidence · {members[0]['proposition_id']}"
        if len(members) == 1
        else (f"{grouping or 'Compound'} · {len(members)} propositions and evidence")
    )
    content = "".join(
        render_proposition(
            member, claim_texts, show_statement=len(members) > 1 or member["statement"] != hypothesis["statement"]
        )
        for member in members
    )
    assessment = render_assessment("Included", render_proposition_assessments(members))
    return (
        f'<article id="{escape_text(ident)}" class="hypothesis" data-origin="{escape_text(origin)}" '
        f'data-kinds="{escape_text(" ".join(kinds))}" data-sections="{escape_text(" ".join(section_ids))}">'
        f'<div class="card-layout"><div><header class="card-meta">'
        f'<a class="record-id" href="#{escape_text(ident)}">{escape_text(ident)}</a>'
        f'<span class="origin">{escape_text(label(origin))}</span><span>{escape_text(" / ".join(map(label, kinds)))}</span></header>'
        f'<h2 dir="auto">{escape_text(hypothesis["statement"])}</h2>'
        f'<p class="card-sections" dir="auto">{escape_text(source_sections)}</p></div>{assessment}</div>'
        f"{disclosure(summary, content)}</article>"
    )


def article_sections(sections):
    titles = {}
    by_node = {}
    for section in sections:
        if section["selected"]:
            section_id = str(len(titles))
            titles[section_id] = section["heading"] or label(section["role"])
            for node_id in section["node_ids"]:
                by_node.setdefault(node_id, []).append(section_id)
    titles[UNMAPPED_SECTION] = "Section unavailable"
    return titles, by_node


def render_run_details(data):
    model = data.get("model") or {}
    coverage = data.get("coverage") or {}
    sections = data.get("sections", [])
    counts = f"{sum(section['selected'] for section in sections)} of {len(sections)}" if sections else None
    metadata = facts(
        [
            ("Graph source", data.get("source")),
            ("Graph hash", data.get("document_hash")),
            ("Claims source", data.get("claims_source")),
            ("Claims hash", data.get("claims_hash")),
            ("Configured model", model.get("configured")),
            ("Models used", " · ".join(model.get("used", []))),
            ("Selected sections", counts),
            ("Source coverage", label(coverage["status"]) if coverage else None),
            (
                "Selected characters",
                f"{coverage['selected_characters']:,} of {coverage['available_characters']:,}" if coverage else None,
            ),
            ("Sections with omitted text", " · ".join(coverage.get("omitted_section_ids", []))),
        ]
    )
    if sections:
        rows = "".join(
            f'<tr><th scope="row" dir="auto">{escape_text(section["heading"] or section["section_id"])}</th>'
            f"<td>{escape_text(section['section_id'])}</td><td>{escape_text(label(section['role']))}</td>"
            f"<td>{escape_text(label(section['reason']))}</td><td>{len(section['node_ids'])}</td></tr>"
            for section in sections
        )
        table = (
            '<div class="table-wrap"><table><thead><tr><th>Heading</th><th>ID</th><th>Role</th>'
            "<th>Decision</th><th>Nodes</th></tr></thead><tbody>" + rows + "</tbody></table></div>"
        )
        metadata += disclosure("Section decisions", table)
    for key, title in [("diagnostics", "Diagnostics"), ("unmatched_claim_ids", "Unmatched claims")]:
        if data.get(key):
            metadata += disclosure(f"{title} ({len(data[key])})", bullets(data[key]))
    if data.get("options"):
        metadata += disclosure(
            "Run options", f"<pre>{escape_text(json.dumps(data['options'], ensure_ascii=False, indent=2))}</pre>"
        )
    return disclosure("Run details", metadata) if metadata else ""


def render_rejected(candidates):
    if not candidates:
        return ""
    content = []
    for item in candidates:
        attribution = item.get("attribution") or {}
        reasons = "\n".join(REJECTION_REASONS.get(reason, label(reason)) for reason in item["reasons"])
        fields = facts(
            [
                ("Reason", reasons or "No reason recorded"),
                ("Attribution", label(attribution["relation"]) if attribution else None),
                ("Attribution rationale", attribution.get("rationale")),
            ]
        )
        content.append(
            f'<section class="proposition card-layout"><div><h3>{escape_text(item["proposition_id"])}</h3>'
            f'<p dir="auto">{escape_text(item["statement"])}</p></div>'
            f"{render_assessment('Rejected', fields)}</section>"
        )
    return disclosure(f"Rejected candidates ({len(candidates)})", "".join(content))


def render(data, title, input_dir):
    hypotheses = data["hypotheses"]
    proposition_index = {item["proposition_id"]: item for item in data["propositions"]}
    origin_counts = Counter(item["origin"] for item in hypotheses)
    kinds = sorted({item["kind"] for item in proposition_index.values()})
    claim_texts = load_claim_texts(proposition_index.values(), input_dir)
    section_titles, sections_by_node = article_sections(data.get("sections", []))
    cards = "".join(
        render_hypothesis(item, proposition_index, claim_texts, sections_by_node, section_titles) for item in hypotheses
    )
    bars = "".join(
        f'<span data-origin="{origin}" style="flex-grow:{origin_counts[origin]}"></span>'
        for origin in ORIGINS
        if origin_counts[origin]
    )
    legend = "".join(
        f'<span data-origin="{origin}"><i></i>{label(origin)} <strong>{origin_counts[origin]}</strong></span>'
        for origin in ORIGINS
    )
    count = len(hypotheses)
    overview = (
        f'<div class="overview"><div class="totals"><div><strong>{count}</strong> Hypotheses</div>'
        f"<div><strong>{len(proposition_index)}</strong> Propositions</div></div>"
        f'<div class="distribution"><div class="bar" aria-hidden="true">{bars}</div>'
        f'<div class="legend">{legend}</div></div></div>'
    )
    filters = ""
    section_groups = ""
    if hypotheses:
        origin_options = "".join(f'<option value="{v}">{label(v)}</option>' for v in ORIGINS if origin_counts[v])
        kind_options = "".join(f'<option value="{escape_text(v)}">{escape_text(label(v))}</option>' for v in kinds)
        filters = (
            '<form id="filters" class="filters" hidden role="search">'
            '<label>Search <input id="search" type="search" placeholder="Statements, IDs, or evidence"></label>'
            f'<label>Origin <select id="origin"><option value="">All origins</option>{origin_options}</select></label>'
            f'<label>Kind <select id="kind"><option value="">All kinds</option>{kind_options}</select></label>'
            '<label>Group by <select id="grouping"><option value="">None</option>'
            '<option value="section">Article section</option></select></label></form>'
            '<p id="result-count" class="result-count" aria-live="polite" hidden></p>'
            '<p id="no-matches" class="empty" hidden>No hypotheses match these filters.</p>'
        )
        section_groups = "".join(
            f'<section class="section-group" data-section="{section_id}" aria-labelledby="section-{section_id}" hidden>'
            f'<header class="section-heading"><h2 id="section-{section_id}" dir="auto">{escape_text(title)}</h2>'
            '<span class="section-count"></span></header><div class="results"></div></section>'
            for section_id, title in section_titles.items()
        )
    else:
        message = EMPTY_REASONS.get(data.get("empty_result_reason"), "This run contains no hypotheses.")
        cards = f'<p class="empty">{escape_text(message)}</p>'
    return PAGE.substitute(
        title=escape_text(title),
        overview=overview,
        filters=filters,
        cards=cards,
        section_groups=section_groups,
        rejected=render_rejected(data.get("rejected_candidates", [])),
        metadata=render_run_details(data),
    )


PAGE = Template(
    r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>$title</title>
  <style>
    :root {
      color-scheme: light; --ink: #192a2d; --muted: #496262; --line: #d4dfdb;
      --paper: #f1f5f1; --explicit: #087468; --synthesized: #6144a1;
    }
    * { box-sizing: border-box; }
    [hidden] { display: none !important; }
    body { margin: 0; color: var(--ink); background: var(--paper); font: 1rem/1.55 system-ui, sans-serif; }
    main { width: min(100% - 2rem, 68rem); margin: 0 auto; padding: clamp(1rem, 5vw, 4rem) 0 4rem; }
    h1, h2 { font-family: Georgia, serif; font-weight: 500; line-height: 1.2; }
    h1 { overflow-wrap: anywhere; font-size: clamp(2.1rem, 5vw, 3.5rem); margin: 0 0 1.75rem; }
    .masthead { padding: clamp(1.25rem, 4vw, 2.5rem); background: #153634; border-radius: 1rem; color: #f4faf4; }
    .overview, .totals, .legend, .card-meta { display: flex; flex-wrap: wrap; align-items: center; gap: .75rem 1.25rem; }
    .overview { justify-content: space-between; gap: 1.25rem 2.5rem; }
    .totals { color: #deeee4; }
    .totals strong { font-size: 1.55rem; margin-right: .24rem; color: #fff; font-variant-numeric: tabular-nums; }
    .distribution { flex: 1 1 16rem; max-width: 25rem; }
    .bar { display: flex; height: .5rem; background: #315350; border-radius: 1rem; overflow: hidden; }
    .bar span { background: var(--accent); }
    .masthead [data-origin="explicit"] { --accent: #69ddc4; }
    .masthead [data-origin="synthesized"] { --accent: #c7adff; }
    .legend { font-size: .875rem; margin-top: .55rem; }
    .legend i { display: inline-block; width: .6rem; height: .6rem; margin-right: .35rem; background: var(--accent); border-radius: 50%; }
    .legend strong { margin-left: .2rem; }
    .filters { display: grid; grid-template-columns: minmax(12rem, 2fr) repeat(3, minmax(8rem, 1fr)); gap: 1rem; margin-top: 1.7rem; }
    label { display: grid; gap: .25rem; font-size: .875rem; font-weight: 650; }
    input, select { font: inherit; font-weight: 400; border: 1px solid #92a6a0; border-radius: .45rem; color: inherit; background: white; padding: .6rem .7rem; min-width: 0; width: 100%; }
    :focus-visible { outline: 3px solid #118575; outline-offset: 3px; }
    .result-count { color: var(--muted); font-size: .875rem; margin: .65rem 0; }
    .results { display: grid; gap: .85rem; }
    .section-group:not([hidden]) ~ .section-group { margin-top: 1.6rem; }
    .section-heading { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: .25rem 1rem; margin-bottom: .55rem; }
    .section-heading h2 { color: #254e48; margin: 0; }
    .section-count, .card-sections { color: var(--muted); font-size: .8rem; }
    .card-sections { margin: -.4rem 0 .85rem; overflow-wrap: anywhere; }
    .section-group .card-sections { display: none; }
    .hypothesis, .empty, .supplement > details { background: #fff; border: 1px solid var(--line); border-radius: .75rem; }
    .hypothesis { --accent: var(--explicit); border-left: .3rem solid var(--accent); padding: 1.2rem clamp(1rem, 3vw, 1.6rem); }
    .hypothesis[data-origin="synthesized"] { --accent: var(--synthesized); }
    .hypothesis:target { outline: 2px solid var(--accent); outline-offset: 2px; }
    .card-meta { gap: .25rem .7rem; color: var(--muted); font-size: .8rem; }
    .card-layout { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: .85rem 1.3rem; align-items: start; }
    .card-layout + details { margin-top: .85rem; }
    .assessment { background: #eef5f2; border: 1px solid var(--line); border-radius: .45rem; padding: .65rem .85rem; font-size: .85rem; }
    .assessment dt { font-size: .75rem; }
    .assessment-status { display: flex; flex-wrap: wrap; gap: .3rem 1.25rem; margin: 0; }
    .assessment-status dd { font-weight: 650; }
    .assessment .facts { display: block; margin: .6rem 0 0; font-size: inherit; }
    .assessment .facts dd + dt { margin-top: .4rem; }
    .proposition-results, .assessment-status + .facts { border-top: 1px solid var(--line); margin-top: .6rem; padding-top: .55rem; }
    .proposition-results h3 { margin: 0; font: 600 .8rem/1.5 ui-monospace, monospace; }
    .proposition-results .facts:first-child { margin-top: 0; }
    .record-id { color: inherit; font-family: ui-monospace, monospace; }
    .origin { border: 1px solid currentColor; border-radius: 1rem; padding: .04rem .55rem; font-weight: 650; color: var(--accent); }
    h2 { overflow-wrap: anywhere; font-size: clamp(1.2rem, 2.2vw, 1.55rem); margin: .6rem 0 .85rem; }
    h3, h4 { font-size: .95rem; margin: 0 0 .5rem; }
    details { border-top: 1px solid var(--line); }
    summary { cursor: pointer; padding: .65rem 0; color: #254e48; font-size: .9rem; font-weight: 650; }
    .details-body { padding: .25rem 0 .4rem; }
    .proposition + .proposition { margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--line); }
    .member-statement { margin: .4rem 0 .7rem; }
    .facts { display: grid; grid-template-columns: minmax(7rem, 11rem) minmax(0, 1fr); gap: .28rem .8rem; margin: .5rem 0 1rem; font-size: .9rem; }
    dt { font-weight: 650; color: var(--muted); }
    dd { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
    figure { background: #eef5f2; margin: .5rem 0 .85rem; padding: .7rem .9rem; border-radius: .4rem; }
    figcaption { color: var(--muted); font: .78rem/1.5 ui-monospace, monospace; }
    blockquote { margin: .35rem 0 0; white-space: pre-wrap; }
    ul { margin: .25rem 0 .75rem; padding-left: 1.4rem; overflow-wrap: anywhere; }
    .claim-list li + li { margin-top: .6rem; }
    .claim-text { white-space: pre-wrap; }
    .claim-provenance { color: var(--muted); font-size: .8rem; }
    pre { white-space: pre-wrap; overflow-wrap: anywhere; font-size: .85rem; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: .875rem; text-align: left; }
    td, th { padding: .35rem .5rem; border-bottom: 1px solid var(--line); }
    .empty { padding: 1rem; margin: .85rem 0 0; color: var(--muted); }
    .supplement { display: grid; gap: .7rem; margin-top: 1.25rem; }
    .supplement > details { padding: 0 1rem; }
    @media (max-width: 44rem) {
      .filters { grid-template-columns: 1fr 1fr; gap: .6rem; }
      .card-layout { grid-template-columns: minmax(0, 1fr); }
    }
    @media (max-width: 36rem) {
      .facts { grid-template-columns: 1fr; gap: .1rem; }
      dd { margin-bottom: .45rem; }
    }
  </style>
</head>
<body>
  <main>
    <header class="masthead"><h1 dir="auto">$title</h1>$overview</header>
    $filters
    <section id="flat-results" class="results" aria-label="Hypotheses">$cards</section>
    <div id="section-results" hidden>$section_groups</div>
    <aside class="supplement" aria-label="Run information">$rejected$metadata</aside>
  </main>
  <script>
    const filters = document.querySelector('#filters');
    if (filters) {
      const search = document.querySelector('#search');
      const origin = document.querySelector('#origin');
      const kind = document.querySelector('#kind');
      const grouping = document.querySelector('#grouping');
      const count = document.querySelector('#result-count');
      const empty = document.querySelector('#no-matches');
      const flatResults = document.querySelector('#flat-results');
      const sectionResults = document.querySelector('#section-results');
      const sections = new Map([...sectionResults.querySelectorAll('.section-group')].map(section => [
        section.dataset.section,
        {section, results: section.querySelector('.results'), count: section.querySelector('.section-count')},
      ]));
      const cards = [...flatResults.querySelectorAll('.hypothesis')].map(card => ({
        card,
        text: card.textContent.toLocaleLowerCase(),
        kinds: card.dataset.kinds.split(' '),
        sections: card.dataset.sections.split(' '),
        copies: [],
      }));
      function update() {
        const terms = search.value.trim().toLocaleLowerCase().split(/\s+/);
        let visible = 0;
        for (const {card, text, kinds, copies} of cards) {
          card.hidden = !(terms.every(term => text.includes(term))
            && (!origin.value || origin.value === card.dataset.origin)
            && (!kind.value || kinds.includes(kind.value)));
          for (const copy of copies) copy.hidden = card.hidden;
          visible += Number(!card.hidden);
        }
        if (!sectionResults.hidden) {
          for (const {section, results, count} of sections.values()) {
            const size = results.querySelectorAll('.hypothesis:not([hidden])').length;
            section.hidden = size === 0;
            count.textContent = size + (size === 1 ? ' hypothesis' : ' hypotheses');
          }
        }
        count.textContent = visible + ' of ' + cards.length + ' shown';
        empty.hidden = visible > 0;
      }
      function changeGrouping() {
        const grouped = grouping.value === 'section';
        for (const entry of cards) {
          for (const copy of entry.copies) copy.remove();
          entry.copies = [];
          if (!grouped) {
            flatResults.append(entry.card);
            continue;
          }
          const [first, ...others] = entry.sections;
          sections.get(first).results.append(entry.card);
          for (const sectionId of others) {
            const copy = entry.card.cloneNode(true);
            copy.removeAttribute('id');
            sections.get(sectionId).results.append(copy);
            entry.copies.push(copy);
          }
        }
        flatResults.hidden = grouped;
        sectionResults.hidden = !grouped;
        update();
      }
      filters.addEventListener('submit', event => event.preventDefault());
      search.addEventListener('input', update);
      origin.addEventListener('change', update);
      kind.addEventListener('change', update);
      grouping.addEventListener('change', changeGrouping);
      filters.hidden = false;
      count.hidden = false;
      changeGrouping();
    }
  </script>
</body>
</html>
"""
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="path to an exported hypotheses.json")
    parser.add_argument("-o", "--output", type=Path, help="HTML path (defaults to the input with an .html extension)")
    parser.add_argument("--title", help="override the article title read from the adjacent run.json")
    args = parser.parse_args()
    output = args.output or args.input.with_suffix(".html")
    try:
        if output.resolve() == args.input.resolve() or (output.exists() and output.samefile(args.input)):
            parser.error("the output path must differ from the input JSON path")
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or any(
            not isinstance(data.get(key), list) for key in ("hypotheses", "propositions")
        ):
            parser.error("expected a hypotheses.json object with hypotheses and propositions arrays")
        run = read_optional_json(args.input.with_name("run.json"))
        article_title = run.get("title") if isinstance(run, dict) else None
        if not isinstance(article_title, str) or not article_title.strip():
            article_title = "Paper hypotheses"
        html = render(data, args.title or article_title, args.input.parent)
        output.write_text(html, encoding="utf-8")
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(output)


if __name__ == "__main__":
    main()
