from __future__ import annotations

import argparse
import asyncio
import json
import logging
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from game_product_analytics.pipeline import analyze_game_reviews
from game_product_analytics.report import save_markdown_report
from game_product_analytics.schemas import ReviewAnalysisRequest


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    load_dotenv()
    parser = argparse.ArgumentParser(description="Analyze Steam reviews for a game")
    parser.add_argument("game_query", nargs="?", help="Steam game name, for example: 'Dota 2'")
    parser.add_argument("--app-id", type=int, help="Steam app id, skips search if provided")
    parser.add_argument("--start-date", type=date.fromisoformat, help="YYYY-MM-DD")
    parser.add_argument("--end-date", type=date.fromisoformat, help="YYYY-MM-DD")
    parser.add_argument("--max-reviews", type=int, default=100)
    parser.add_argument("--language", default="all")
    parser.add_argument(
        "--provider",
        choices=["openai", "opencode", "ollama"],
        help="LLM provider override (default: from LLM_PROVIDER settings)",
    )
    parser.add_argument("--model", help="LLM model override for the selected provider")
    parser.add_argument("--out-dir", default="reports", help="Directory for .md reports (default: reports/)")
    parser.add_argument("--json", action="store_true", help="Print raw JSON to stdout")
    args = parser.parse_args()

    request = ReviewAnalysisRequest(
        game_query=args.game_query,
        app_id=args.app_id,
        start_date=args.start_date,
        end_date=args.end_date,
        max_reviews=args.max_reviews,
        language=args.language,
        llm_provider=args.provider,
        llm_model=args.model,
    )
    response = asyncio.run(analyze_game_reviews(request))

    report_path = save_markdown_report(response, Path(args.out_dir))
    print(f"Report saved: {report_path}")

    if args.json:
        print(json.dumps(response.model_dump(mode="json"), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
