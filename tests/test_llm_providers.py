"""Targeted tests for LLM provider selection and fallback behavior."""

from __future__ import annotations

import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from game_product_analytics.config import Settings
from game_product_analytics.llm import OpenAICompatibleClient, analyze_reviews, build_llm_client
from game_product_analytics.schemas import ReviewAnalysisRequest, SteamReview


def make_settings(**overrides: object) -> Settings:
    defaults: dict[str, object] = {
        "llm_provider": "auto",
        "openai_api_key": "",
        "openai_base_url": "https://api.openai.com/v1",
        "openai_model": "gpt-4o-mini",
        "opencode_api_key": "",
        "opencode_base_url": "https://opencode.ai/inference/go/openai/v1",
        "opencode_model": "glm-5.3-flash",
        "ollama_base_url": "http://localhost:11434",
        "ollama_model": "gemma3:27b",
        "ollama_timeout_seconds": 1800,
        "ollama_keep_alive": "30m",
        "ollama_unload_after_task": True,
        "ollama_num_ctx": 4096,
        "ollama_num_predict": 800,
        "cache_dir": Path("/tmp/opencode/game-product-analytics-tests"),
        "steam_min_request_interval_seconds": 1.2,
        "steam_page_delay_seconds": 1.2,
        "steam_max_retries": 3,
        "steam_retry_base_seconds": 1.5,
        "steam_retry_max_seconds": 15.0,
        "steam_rate_limit_cooldown_seconds": 3600.0,
        "steam_forbidden_cooldown_seconds": 86400.0,
        "steam_search_cache_ttl_seconds": 2592000,
        "steam_reviews_cache_ttl_seconds": 604800,
        "analysis_cache_ttl_seconds": 604800,
        "max_reviews_default": 100,
        "max_reviews_limit": 500,
        "user_agent": "test-agent",
    }
    defaults.update(overrides)
    return Settings(**defaults)  # type: ignore[arg-type]


def make_review(text: str = "Great game, fun mechanics", voted_up: bool = True) -> SteamReview:
    return SteamReview(
        recommendation_id="1",
        app_id=570,
        review=text,
        voted_up=voted_up,
        timestamp_created=datetime(2026, 1, 1),
    )


class ResolvedProviderTests(unittest.TestCase):
    def test_auto_prefers_openai_then_opencode_then_ollama(self) -> None:
        self.assertEqual(make_settings(openai_api_key="key").resolved_llm_provider, "openai")
        self.assertEqual(make_settings(opencode_api_key="key").resolved_llm_provider, "opencode")
        self.assertEqual(make_settings().resolved_llm_provider, "ollama")

    def test_auto_prefers_openai_over_opencode(self) -> None:
        settings = make_settings(openai_api_key="key", opencode_api_key="key")
        self.assertEqual(settings.resolved_llm_provider, "openai")

    def test_explicit_provider_wins_over_auto(self) -> None:
        settings = make_settings(llm_provider="opencode", openai_api_key="key")
        self.assertEqual(settings.resolved_llm_provider, "opencode")


class BuildClientTests(unittest.IsolatedAsyncioTestCase):
    def test_opencode_client_uses_inference_api(self) -> None:
        client = build_llm_client(make_settings(llm_provider="opencode", opencode_api_key="key"))
        assert isinstance(client, OpenAICompatibleClient)
        self.assertEqual(client.base_url, "https://opencode.ai/inference/go/openai/v1")
        self.assertEqual(client.model, "glm-5.3-flash")

    def test_opencode_client_requires_api_key(self) -> None:
        with self.assertRaises(RuntimeError) as ctx:
            build_llm_client(make_settings(llm_provider="opencode"))
        self.assertIn("OPENCODE_API_KEY", str(ctx.exception))

    def test_model_override(self) -> None:
        client = build_llm_client(
            make_settings(llm_provider="opencode", opencode_api_key="key"),
            model="deepseek-v4.1-flash",
        )
        assert isinstance(client, OpenAICompatibleClient)
        self.assertEqual(client.model, "deepseek-v4.1-flash")

    def test_unsupported_provider(self) -> None:
        with self.assertRaises(RuntimeError):
            build_llm_client(make_settings(llm_provider="unknown"))

    async def test_opencode_request_identifies_client(self) -> None:
        """OpenCode Go asks external clients for a custom UA and session header."""
        client = OpenAICompatibleClient(
            "key",
            "https://opencode.ai/inference/go/openai/v1",
            "glm-5.3-flash",
            provider="opencode",
            user_agent="game-product-analytics/0.2",
        )
        captured: dict[str, str] = {}

        class FakeResponse:
            def raise_for_status(self) -> None:
                return None

            def json(self) -> dict:
                return {
                    "choices": [{"message": {"content": "{}"}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                }

        class FakeAsyncClient:
            def __init__(self, **_: object) -> None:
                pass

            async def __aenter__(self) -> "FakeAsyncClient":
                return self

            async def __aexit__(self, *_: object) -> None:
                return None

            async def post(self, url: str, *, headers: dict[str, str], **_: object) -> FakeResponse:
                captured["url"] = url
                captured["headers"] = headers
                return FakeResponse()

        with mock.patch("game_product_analytics.llm.httpx.AsyncClient", FakeAsyncClient):
            await client.complete(system="s", user="u")

        self.assertEqual(captured["url"], "https://opencode.ai/inference/go/openai/v1/chat/completions")
        self.assertEqual(captured["headers"]["User-Agent"], "game-product-analytics/0.2")
        self.assertEqual(captured["headers"]["x-opencode-session"], client.session_id)


class RequestValidationTests(unittest.TestCase):
    def test_llm_provider_override_accepted(self) -> None:
        request = ReviewAnalysisRequest(game_query="Dota 2", llm_provider="opencode", llm_model="glm-5.3-flash")
        self.assertEqual(request.llm_provider, "opencode")

    def test_llm_provider_override_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ReviewAnalysisRequest(game_query="Dota 2", llm_provider="claude")


class AnalyzeReviewsTests(unittest.IsolatedAsyncioTestCase):
    async def test_fallback_on_llm_failure(self) -> None:
        settings = make_settings(llm_provider="opencode", opencode_api_key="key")
        reviews = [
            make_review("The game crashes on launch", voted_up=False),
            make_review(),
        ]
        with mock.patch("game_product_analytics.llm.build_llm_client", side_effect=RuntimeError("boom")):
            result = await analyze_reviews(reviews, settings=settings)
        self.assertIn("Fallback analysis is keyword-based", result.summary)
        self.assertEqual(result.sentiment.positive, 1)
        self.assertEqual(result.sentiment.negative, 1)

    async def test_empty_reviews_skip_llm(self) -> None:
        settings = make_settings(llm_provider="opencode", opencode_api_key="key")
        with mock.patch("game_product_analytics.llm.build_llm_client") as build:
            result = await analyze_reviews([], settings=settings)
        build.assert_not_called()
        self.assertEqual(result.summary, "No reviews found for the selected period.")


if __name__ == "__main__":
    unittest.main()
