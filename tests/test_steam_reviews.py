"""Tests for the IUserReviewsService/GetAppReviews migration in steam.py."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

from game_product_analytics.steam import STEAM_REVIEWS_URL, SteamClient
from tests.test_llm_providers import make_settings


def make_item(
    recommendation_id: str = "1",
    *,
    voted_up: bool = True,
    timestamp_created: int = 1_800_000_000,
    review: str = "Great game",
    playtime_minutes: int = 600,
    weighted_vote_score: float | int = 0.75,
) -> dict:
    return {
        "recommendationid": recommendation_id,
        "author": {"steamid": "7656119", "playtime_forever": playtime_minutes},
        "language": "english",
        "review": review,
        "voted_up": voted_up,
        "timestamp_created": timestamp_created,
        "timestamp_updated": timestamp_created,
        "votes_up": 3,
        "votes_funny": 0,
        "weighted_vote_score": weighted_vote_score,
    }


class FetchReviewsTests(unittest.IsolatedAsyncioTestCase):
    def _make_client(self, cache_dir: Path) -> SteamClient:
        return SteamClient(settings=make_settings(cache_dir=cache_dir))

    async def test_uses_official_api_with_input_json(self) -> None:
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            client = self._make_client(Path(tmp))
            page = {"response": {"reviews": [make_item()], "cursor": None}}
            with mock.patch.object(client, "_request_json", return_value=page) as request:
                reviews = await client.fetch_reviews(570, max_reviews=5, language="all")

            self.assertEqual(len(reviews), 1)
            request.assert_called_once()
            url = request.call_args.args[0]
            self.assertEqual(url, STEAM_REVIEWS_URL)
            input_json = json.loads(request.call_args.kwargs["params"]["input_json"])
            self.assertEqual(input_json["appid"], 570)
            self.assertEqual(input_json["filter"], 1)  # Recent
            self.assertEqual(input_json["languages"], ["all"])
            self.assertEqual(input_json["review_type"], 0)
            self.assertEqual(input_json["purchase_type"], 1)
            self.assertEqual(input_json["cursor"], "*")
            self.assertNotIn("date_range_start", input_json)
            await client.close()

    async def test_date_range_passed_when_both_dates_set(self) -> None:
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            client = self._make_client(Path(tmp))
            page = {"response": {"reviews": [], "cursor": None}}
            with mock.patch.object(client, "_request_json", return_value=page) as request:
                await client.fetch_reviews(
                    570,
                    start_date=date(2026, 1, 1),
                    end_date=date(2026, 1, 31),
                    max_reviews=5,
                )
            input_json = json.loads(request.call_args.kwargs["params"]["input_json"])
            self.assertIn("date_range_start", input_json)
            self.assertIn("date_range_end", input_json)
            await client.close()

    async def test_client_side_date_filter(self) -> None:
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            client = self._make_client(Path(tmp))
            created = int(datetime(2026, 6, 15, tzinfo=timezone.utc).timestamp())
            page = {
                "response": {
                    "reviews": [
                        make_item("in-range", timestamp_created=created),
                        make_item("too-old", timestamp_created=created - 86_400 * 60),
                        make_item("too-new", timestamp_created=created + 86_400 * 60),
                    ],
                    "cursor": None,
                }
            }
            with mock.patch.object(client, "_request_json", return_value=page):
                reviews = await client.fetch_reviews(
                    570,
                    start_date=date(2026, 6, 1),
                    end_date=date(2026, 6, 30),
                    max_reviews=10,
                )
            self.assertEqual([r.recommendation_id for r in reviews], ["in-range"])
            await client.close()

    async def test_result_is_cached(self) -> None:
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            client = self._make_client(Path(tmp))
            page = {"response": {"reviews": [make_item()], "cursor": None}}
            with mock.patch.object(client, "_request_json", return_value=page) as request:
                await client.fetch_reviews(570, max_reviews=5)
                await client.fetch_reviews(570, max_reviews=5)
            request.assert_called_once()
            await client.close()

    async def test_parses_numeric_weighted_vote_score(self) -> None:
        with tempfile.TemporaryDirectory(dir="/tmp/opencode") as tmp:
            client = self._make_client(Path(tmp))
            page = {"response": {"reviews": [make_item(weighted_vote_score=0.91)], "cursor": None}}
            with mock.patch.object(client, "_request_json", return_value=page):
                reviews = await client.fetch_reviews(570, max_reviews=5)
            self.assertEqual(reviews[0].weighted_vote_score, 0.91)
            self.assertEqual(reviews[0].playtime_forever_hours, 10.0)
            await client.close()


if __name__ == "__main__":
    unittest.main()
