"""Local Steam study pilot. The single-game CLI and API use their existing entry points."""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from game_product_analytics.pilot_analysis import assess
from game_product_analytics.pilot_data import Assessment, Evidence, Study, collect, write_new
from game_product_analytics.pilot_report import render


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect, assess, or render a local Steam study")
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("collect", "assess", "render"):
        command = actions.add_parser(action)
        command.add_argument("study", type=Path)
        if action in {"assess", "render"}:
            command.add_argument("evidence", type=Path)
        if action == "render":
            command.add_argument("assessment", type=Path)
        command.add_argument("output", type=Path)
    args = parser.parse_args()

    try:
        if args.output.exists() or args.output.is_symlink():
            raise FileExistsError(f"Output already exists: {args.output}")
        study = Study.model_validate_json(args.study.read_bytes())
        if args.action == "collect":
            content = asyncio.run(collect(study)).model_dump_json(indent=2)
        else:
            evidence = Evidence.model_validate_json(args.evidence.read_bytes())
            root = args.study.parent
            if args.action == "assess":
                content = asyncio.run(assess(study, evidence, root)).model_dump_json(indent=2)
            else:
                assessment = Assessment.model_validate_json(args.assessment.read_bytes())
                content = render(study, evidence, assessment, root, args.output.parent)
        write_new(args.output, content)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(args.output)


if __name__ == "__main__":
    main()
