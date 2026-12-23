from __future__ import annotations

import os
from html import escape
from pathlib import Path
from urllib.parse import quote

from pydantic import AnyHttpUrl

from game_product_analytics.pilot_data import (
    Assessment, Evidence, Game, GameAssessment, GameEvidence, Source, Study, local_image, validate_scope,
)


STYLE = """
body { background:#f7f8fa; color:#1e2833; font:16px/1.5 system-ui,sans-serif; margin:2rem auto; padding:0 1rem; max-width:76rem }
h1,h2,h3 { line-height:1.2; margin-top:1.4em }
a { color:#075aa5 }
section, figure { background:#fff; border:1px solid #d6dfe7; border-radius:.6rem; padding:1rem; margin:1rem 0 }
table { border-collapse:collapse; width:100%; text-align:left }
th,td { border-bottom:1px solid #d6dfe7; padding:.45rem; vertical-align:top }
.table { overflow-x:auto }
.gallery { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,24rem),1fr)); gap:1rem }
figure { margin:0 }
figure img { width:100%; height:auto; border-radius:.3rem }
blockquote { white-space:pre-wrap; margin:.5rem 0 .25rem; padding-left:.75rem; border-left:.2rem solid #adc8e0 }
dt { font-weight:650 }
dd { margin:0 0 .5rem 0 }
.missing { color:#724c00 }
"""

MISSING = '<span class="missing">Missing</span>'


def _link(url: AnyHttpUrl, label: str) -> str:
    return f'<a href="{escape(str(url))}">{escape(label)}</a>'


def _source(source: Source | None, label: str) -> str:
    if source is None:
        return f"{escape(label)}: {MISSING}"
    time = source.observed_at.isoformat(timespec="seconds")
    note = f" — {escape(source.note)}" if source.note else ""
    return f"{_link(source.url, label)} · {escape(time)}{note}"


def _value(value: str | int | None) -> str:
    return MISSING if value is None else escape(f"{value:,}" if isinstance(value, int) else value)


def _market_row(game: Game, data: GameEvidence) -> str:
    store, population, players = data.store, data.population, data.players
    status = {True: "Yes", False: "No", None: None}[store.early_access] if store else None
    positive = None
    if population and population.total and population.positive is not None:
        positive = f"{population.positive / population.total:.1%}"
    cells = [
        _value(store.release if store else None),
        _value(status),
        _value(store.price if store else None),
        _value(f"{store.discount_percent}%" if store and store.discount_percent is not None else None),
        _value(population.total if population else None),
        _value(positive),
        _value(players.concurrent if players else None),
    ]
    return f'<tr><th scope="row">{escape(game.name)}</th>' + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>"


def _visuals(
    study: Study, game: Game, assessment: GameAssessment, root: Path, destination: Path,
) -> str:
    if assessment.visuals.keys() - {shot.id for shot in game.screenshots}:
        raise ValueError(f"Unknown screenshot in assessment for app {game.app_id}")
    parts = ['<h3>Gameplay screenshots</h3><div class="gallery">']
    if not game.screenshots:
        parts.append(f"<p>{MISSING} — no gameplay capture supplied.</p>")
    for shot in game.screenshots:
        image = local_image(root, shot.path)
        relative = quote(Path(os.path.relpath(image, destination)).as_posix())
        tags = assessment.visuals.get(shot.id)
        source = _source(shot.source, "Screenshot source")
        if shot.image_url:
            source += f' · {_link(shot.image_url, "Original image")}'
        parts.append("<figure>")
        if image.is_file():
            parts.append(f'<img src="{escape(relative)}" alt="{escape(game.name)} gameplay capture {escape(shot.id)}">')
        else:
            parts.append(f"<p>{MISSING} — local image file.</p>")
        parts.append(f"<figcaption><p>{source}</p>")
        if tags is None:
            parts.append(f"<p>Label provenance: {MISSING}</p>")
        else:
            if tags.labels.keys() - study.visual_criteria.keys():
                raise ValueError(f"Unknown visual criterion for app {game.app_id}, screenshot {shot.id}")
            parts.append(f"<p>Label provenance: {escape(tags.method)}. {escape(tags.note)}</p><dl>")
            for name in study.visual_criteria:
                parts.append(f"<dt>{escape(name)}</dt><dd>{_value(tags.labels.get(name))}</dd>")
            parts.append("</dl>")
        parts.append("</figcaption></figure>")
    parts.append("</div>")
    return "\n".join(parts)


def _reviews(study: Study, data: GameEvidence, assessment: GameAssessment) -> str:
    sample = {review.id: review for review in data.reviews}
    reviewed_ids: set[str] = set()
    themes: dict[str, list[str]] = {name: [] for name in study.review_criteria}
    for reviewed in assessment.reviews:
        if reviewed.id not in sample or reviewed.id in reviewed_ids:
            raise ValueError(f"Unknown or duplicate reviewed ID: {reviewed.id}")
        reviewed_ids.add(reviewed.id)
        row = sample[reviewed.id]
        seen: set[str] = set()
        for item in reviewed.themes:
            if item.criterion not in themes or item.criterion in seen:
                raise ValueError(f"Unknown or duplicate theme for review {row.id}: {item.criterion}")
            if not item.quote.strip() or item.quote not in row.text:
                raise ValueError(f"Excerpt is not verbatim in review {row.id}")
            seen.add(item.criterion)
            themes[item.criterion].append(
                f'<blockquote>{escape(item.quote)}</blockquote>'
                f'<p>{_link(row.url, "Steam review")} · {row.polarity} · {escape(row.published)} · ID {escape(row.id)}</p>'
            )

    positive = sum(row.polarity == "positive" for row in sample.values())
    reviewed_positive = sum(sample[key].polarity == "positive" for key in reviewed_ids)
    count = len(reviewed_ids)
    parts = [
        "<h3>Review evidence</h3>",
        f"<p>Collected: <strong>{len(sample)}</strong> unique ({positive} positive, {len(sample) - positive} negative). "
        f"Analyzed: <strong>{count}</strong> unique ({reviewed_positive} positive, {count - reviewed_positive} negative). "
        "Each review counts at most once per theme. Theme counts describe this sample only.</p>",
        f"<p>Analysis: {_value(assessment.review_method or None)}.</p>",
    ]
    if data.review_sources:
        parts.extend(f"<p>{_source(source, 'Sample source')}</p>" for source in data.review_sources)
    else:
        parts.append(f"<p>Sample source: {MISSING}</p>")
    for name, mentions in themes.items():
        count_label = f"{len(mentions)}/{count}" if count else "not measured"
        parts.append(f"<h4>{escape(name)} — {count_label}</h4>")
        parts.extend(mentions or [f"<p>{'No verified mentions in the analyzed sample.' if count else MISSING}</p>"])
    return "\n".join(parts)


def render(study: Study, evidence: Evidence, assessment: Assessment, root: Path, destination: Path) -> str:
    validate_scope(study, evidence, assessment)
    selection = study.reviews
    parts = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{escape(study.id)} | Steam study</title><style>{STYLE}</style></head><body>",
        f"<h1>Steam study: {escape(study.id)}</h1><p><strong>Question:</strong> {escape(study.question)}</p>",
        f"<p><strong>Review selection:</strong> {escape(selection.language)}; {selection.start_date}–{selection.end_date} UTC; "
        f"cap of {selection.per_polarity} per polarity per game. {escape(selection.method)}</p>",
        f"<p><strong>Criteria version:</strong> {escape(study.criteria_version)}.</p><details><summary>Study criteria</summary><dl>",
    ]
    for criterion, description in [*study.visual_criteria.items(), *study.review_criteria.items()]:
        parts.append(f"<dt>{escape(criterion)}</dt><dd>{escape(description)}</dd>")
    parts.extend([
        "</dl></details>",
        f"<section><h2>Steam market snapshot · {escape(study.region)}</h2>",
        "<p>Concurrent players are point-in-time observations. Steam review totals use the source scope stated below. "
        "The table gives market context; it cannot measure the market effect of an art direction. No sales or wishlist estimates.</p>",
        '<div class="table"><table><thead><tr><th scope="col">Game</th><th scope="col">Release</th><th scope="col">Early Access</th>'
        '<th scope="col">Regional price</th><th scope="col">Discount</th><th scope="col">Steam review total</th>'
        '<th scope="col">Steam positive share</th><th scope="col">Concurrent players</th></tr></thead><tbody>',
    ])
    for game in study.games:
        parts.append(_market_row(game, evidence.games.get(game.app_id, GameEvidence())))
    parts.append("</tbody></table></div></section>")

    for game in study.games:
        data = evidence.games.get(game.app_id, GameEvidence())
        analysis = assessment.games.get(game.app_id, GameAssessment())
        parts.append(f"<section><h2>{escape(game.name)}</h2><p>{escape(game.role)} · Steam app {game.app_id}</p>")
        parts.append(_visuals(study, game, analysis, root, destination))
        parts.append(_reviews(study, data, analysis))
        parts.append("<h3>Market sources and observation times</h3><ul>")
        for key, label in (("store", "Steam store"), ("population", "Steam review population"), ("players", "Concurrent players")):
            item = getattr(data, key)
            parts.append(f"<li>{_source(item.source if item else None, label)}</li>")
        parts.append("</ul>")
        for note in [*data.gaps, *analysis.notes]:
            parts.append(f"<p>{escape(note)}</p>")
        parts.append("</section>")
    parts.extend([
        f"<section><h2>Vision outcome</h2><p>{_value(assessment.vision_outcome or None)}</p>",
        f"<h2>Prototype test</h2><p>{_value(assessment.prototype_test or None)}</p></section>",
        "</body></html>",
    ])
    return "\n".join(parts)
