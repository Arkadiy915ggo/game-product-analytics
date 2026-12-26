# Local Steam study pilot

The pilot writes one local HTML report combining gameplay captures, cited review themes, and market observations. It uses a small JSON study file and two saved snapshots. It is separate from the `game-analytics` single-game CLI and the FastAPI endpoints.

## Run

From the repository root, with the project dependencies installed (for example using `uv sync --frozen`, or the virtual environment described in the README):

```bash
export PYTHONPATH=src
STUDY_DIR="$HOME/.local/share/game-product-analytics/example-study"
export CACHE_DIR="$STUDY_DIR/cache"
export OLLAMA_BASE_URL=http://127.0.0.1:11434

python -m game_product_analytics.pilot collect "$STUDY_DIR/study.json" "$STUDY_DIR/evidence.json"
python -m game_product_analytics.pilot assess "$STUDY_DIR/study.json" "$STUDY_DIR/evidence.json" "$STUDY_DIR/assessment-candidate.json"
python -m game_product_analytics.pilot render "$STUDY_DIR/study.json" "$STUDY_DIR/evidence.json" "$STUDY_DIR/assessment.json" "$STUDY_DIR/report.html"
```

Create `STUDY_DIR` and its `study.json` before running the first command. Keep the directory, source captures, and report outside the Git working tree. Each command requires an unused output path. `collect` calls Steam; `assess` calls Ollama on loopback only; `render` reads local files. The generated report opens from disk and loads local images. Following a source link opens the original site separately. Move the report and the study assets together to retain relative image links.

## Study input

Use your own app IDs, installed model tag, question and criteria. The names, IDs, model, and URL in this example are synthetic placeholders.

```json
{
  "id": "example-study",
  "question": "Can players identify interactive objects quickly?",
  "region": "CA",
  "criteria_version": "v1",
  "visual_criteria": {"Object contrast": "Compare foreground objects with terrain."},
  "review_criteria": {"Navigation": "Look for explicit comments on finding the next objective."},
  "reviews": {
    "language": "english",
    "start_date": "2026-01-01",
    "end_date": "2026-01-31",
    "per_polarity": 4,
    "method": "Newest first, from Steam, within the inclusive UTC dates."
  },
  "model": "installed-model-tag",
  "games": [
    {
      "app_id": 101,
      "name": "Example Game",
      "role": "Visual reference",
      "screenshots": [
        {
          "id": "frame-1",
          "path": "images/frame-1.jpg",
          "source": {"url": "https://example.invalid/screenshot", "observed_at": "2026-02-01T10:00:00Z"}
        }
      ]
    }
  ]
}
```

Capture files can be JPEG, PNG or WebP. Use paths relative to `study.json`, and record the source and UTC collection time. An optional `image_url` can identify the original image independently of the page link. Keep publisher footage and real gameplay settings distinct in `source.note`. Original zoom, motion, and in-play readability may not be observable in a frame.

## Evidence and assessment

- **Evidence:** the saved file has `study_id` and `games` keyed by app ID. Each game may have `store`, `population`, `players`, `reviews`, `review_sources` and `gaps`. Market observations carry `source` (`url`, `observed_at`, optional `note`). Store fields are `release`, `early_access`, `price` and `discount_percent`; review population fields are `total` and `positive`; the player field is `concurrent`. Keep unknown values `null` or omit them. `Free`, `0%`, and zero players are real values. Player counts are instantaneous.
- **Review collection:** uses the existing Steam client and its cache/cooldown, including the official `IUserReviewsService/GetAppReviews` endpoint. Polarity maps to API values `1=positive`, `2=negative`, `0=all`; caches keep polarity separate. The pilot requests up to eight reviews per polarity per game. It removes empty or duplicate results after collection, so reported coverage may be smaller. The review population is a separate observation. If a source fails or you collect manually, save the actual method and scope, and record the gap. A Steam Community fallback can be supplied manually using public individual review links: each saved review has `id`, `url`, `text`, `polarity` (`positive` or `negative`) and `published`. Save the source and time of the selection in `review_sources`.
- **Assessment:** use the candidate as a starting point for `assessment.json`, or write it manually. Preserve `study_id`, `criteria_version`, and the apps in `games`. A game can contain `review_method`, analyzed `reviews`, `visuals`, and `notes`. Each analyzed review has `id` and `themes` (possibly empty); each theme has `criterion` and a short verbatim `quote` from that review. The model sees at most the first 800 characters per review; review full source text for manual decisions. The renderer rejects unknown, duplicate, or unverifiable excerpts. Theme counts use the number of unique reviews actually assessed. Do not treat a balanced polarity sample as a popularity estimate.
- **Vision:** `visuals` is keyed by screenshot ID. Use `method` (`manual` or `ollama`), `labels` keyed by visual criterion, and an optional `note`. Compare candidate labels with the saved images before accepting them. Record the model and outcome in `vision_outcome`; use manual labels if it is unavailable or unreliable. Use `prototype_test` to state one concrete comparison to run in play.

The saved assessment and evidence can be supplied directly to `render` without Steam, Ollama or a database. The neutral tests render different questions, games, criteria and regions through the same command, and cover a missing market observation and the existing CLI/API path:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
