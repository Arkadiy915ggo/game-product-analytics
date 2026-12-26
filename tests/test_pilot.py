import asyncio
import base64
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from game_product_analytics.cli import main as single_game_cli
from game_product_analytics.config import load_settings
from game_product_analytics.main import app
from game_product_analytics.pilot import main as pilot_cli
from game_product_analytics.pilot_analysis import _assess_reviews
from game_product_analytics.pilot_data import Study, collect


SOURCE = {"url": "https://example.invalid/source", "observed_at": "2026-01-03T00:00:00Z"}
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a+YQAAAAASUVORK5CYII=")


def study_input(study_id, app_id, name, criterion, region):
    return {
        "id": study_id, "question": f"How useful is {criterion}?", "region": region,
        "criteria_version": "v1", "visual_criteria": {criterion: "Look for a visible cue."},
        "review_criteria": {criterion: "Look for direct mentions."}, "model": "fixture",
        "reviews": {
            "language": "english", "start_date": "2026-01-01", "end_date": "2026-01-02",
            "per_polarity": 1, "method": "Synthetic fixture",
        },
        "games": [{
            "app_id": app_id, "name": name, "role": "Synthetic reference",
            "screenshots": [{"id": "frame", "path": "frame.png", "source": SOURCE}],
        }],
    }


class PilotTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def save(self, filename, data):
        path = self.root / filename
        path.write_text(json.dumps(data), encoding="utf-8")
        return str(path)

    def render_fixture(self, study_id, app_id, name, criterion, region, *, artificial_quote=None):
        key = str(app_id)
        study = study_input(study_id, app_id, name, criterion, region)
        evidence = {
            "study_id": study_id,
            "games": {key: {
                "store": {"source": SOURCE, "price": "Free", "discount_percent": 0},
                "players": {"source": SOURCE, "concurrent": 0},
                "reviews": [{
                    "id": "review-a", "url": "https://example.invalid/review/a",
                    "text": "Useful <markers> are visible.", "polarity": "positive", "published": "2026-01-02",
                }, {
                    "id": "review-b", "url": "https://example.invalid/review/b",
                    "text": "Unanalyzed text.", "polarity": "negative", "published": "2026-01-02",
                }],
                "review_sources": [SOURCE],
            }},
        }
        assessment = {
            "study_id": study_id, "criteria_version": "v1",
            "games": {key: {
                "reviews": [{"id": "review-a", "themes": [
                    {"criterion": criterion, "quote": artificial_quote or "Useful <markers>"},
                ]}],
                "visuals": {"frame": {"method": "manual", "labels": {criterion: "High contrast"}}},
            }},
        }
        (self.root / "frame.png").write_bytes(PIXEL)
        output = self.root / f"{study_id}.html"
        args = [
            "pilot", "render", self.save("study.json", study), self.save("evidence.json", evidence),
            self.save("assessment.json", assessment), str(output),
        ]
        with (
            patch.object(sys, "argv", args),
            patch("socket.socket.connect", side_effect=AssertionError("render attempted network access")),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            pilot_cli()
        return output.read_text(encoding="utf-8")

    def test_same_offline_command_with_different_study_and_missing_fields(self):
        one = self.render_fixture("one", 101, "Example One", "Signs", "US")
        two = self.render_fixture("two", 202, "Example Two", "Maps", "JP")
        self.assertIn("Example One", one)
        self.assertIn("Signs — 1/1", one)
        self.assertNotIn("Example One", two)
        self.assertIn("Maps — 1/1", two)
        self.assertIn("market snapshot · JP", two)
        self.assertIn("Collected: <strong>2</strong>", two)
        self.assertIn("Analyzed: <strong>1</strong>", two)
        self.assertIn('src="frame.png"', two)
        self.assertIn("Useful &lt;markers&gt;", two)
        self.assertIn('href="https://example.invalid/review/a"', two)
        self.assertIn('<td>Free</td><td>0%</td><td><span class="missing">Missing</span></td>', two)
        self.assertIn("<td>0</td>", two)

    def test_report_rejects_non_verbatim_quote(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as failure:
            self.render_fixture("one", 101, "Example One", "Signs", "US", artificial_quote="Changed")
        self.assertEqual(failure.exception.code, 2)
        self.assertFalse((self.root / "one.html").exists())

    def test_analysis_distinguishes_invalid_evidence_from_no_mentions(self):
        study = Study.model_validate(study_input("one", 101, "Example One", "Signs", "US"))
        client = AsyncMock()
        client.complete_json.return_value = json.dumps({"reviews": [
            {"id": 1, "themes": [{"criterion": "Signs", "quote": "Invented"}]},
            {"id": "2", "themes": []},
            {"id": "3", "themes": [{"criterion": "Signs", "quote": "Useful signs"}]},
        ]})
        reviewed, discarded = asyncio.run(_assess_reviews(client, study, {
            "first": "Nothing to quote.", "second": "This was enjoyable.", "third": "Useful signs are visible.",
        }))
        self.assertEqual([row.id for row in reviewed], ["second", "third"])
        self.assertEqual(reviewed[0].themes, [])
        self.assertEqual(reviewed[1].themes[0].quote, "Useful signs")
        self.assertEqual(discarded, 1)

    def test_shared_steam_client_and_legacy_entry_points(self):
        review_types = []

        def steam_response(request):
            params = request.url.params
            if request.url.path == "/api/appdetails":
                self.assertEqual(params["cc"], "US")
                return httpx.Response(200, json={"101": {"success": True, "data": {"is_free": True}}})
            if "GetNumberOfCurrentPlayers" in request.url.path:
                return httpx.Response(200, json={"response": {"result": 1, "player_count": 0}})
            if params.get("num_per_page") == "0":
                return httpx.Response(200, json={"query_summary": {"total_reviews": 900, "total_positive": 700}})
            payload = json.loads(params["input_json"])
            polarity = payload["review_type"]
            review_types.append(polarity)
            index = 2 if polarity == 2 else 1
            return httpx.Response(200, json={"response": {"reviews": [{
                "recommendationid": str(index), "author": {"steamid": str(index)}, "review": "The signs are clear.",
                "voted_up": index == 1, "timestamp_created": 1767312000, "language": "english",
            }], "cursor": None}})

        real_async_client = httpx.AsyncClient

        def fake_async_client(*args, **kwargs):
            kwargs["transport"] = httpx.MockTransport(steam_response)
            return real_async_client(*args, **kwargs)

        load_settings.cache_clear()
        self.addCleanup(load_settings.cache_clear)
        settings = {"CACHE_DIR": str(self.root / "cache"), "STEAM_MIN_REQUEST_INTERVAL_SECONDS": "0"}
        with patch.dict(os.environ, settings), patch("game_product_analytics.steam.httpx.AsyncClient", fake_async_client):
            study = Study.model_validate(study_input("one", 101, "Example One", "Signs", "US"))
            evidence = asyncio.run(collect(study)).games[101]
            self.assertEqual(evidence.population.total, 900)
            self.assertEqual(len(evidence.reviews), 2)
            self.assertEqual(evidence.players.concurrent, 0)
            with patch("game_product_analytics.llm.build_llm_client", side_effect=RuntimeError("test fallback")):
                args = ["game-analytics", "--app-id", "101", "--max-reviews", "1", "--out-dir", str(self.root), "--json"]
                output = io.StringIO()
                with patch.object(sys, "argv", args), contextlib.redirect_stdout(output):
                    single_game_cli()
                with TestClient(app) as api:
                    response = api.post("/analysis/reviews", json={"app_id": 101, "max_reviews": 2})
            cli_payload = json.loads(output.getvalue().split("\n", 1)[1])
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), cli_payload)
            self.assertEqual(cli_payload["reviews_count"], 1)
            self.assertEqual(len(list(self.root.glob("*.md"))), 1)
        self.assertEqual(review_types, [1, 2, 0, 0])


if __name__ == "__main__":
    unittest.main()
