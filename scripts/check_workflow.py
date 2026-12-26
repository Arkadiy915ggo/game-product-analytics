"""Read-only checks for the repository's shared delivery workflow.

Run from any directory with Python 3.11+. Never changes files or Git state.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT / "game-product-analytics"
COLUMNS = {
    "Backlog": "backlog",
    "Ready": "ready",
    "In Progress": "in-progress",
    "Review": "review",
    "Blocked": "blocked",
    "Done": "done",
}
WIKI = re.compile(r"\[\[(.*?)\]\]")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def metadata(path: Path) -> dict[str, str]:
    """Parse the workflow's flat scalar frontmatter, not general YAML."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    frontmatter, separator, _ = text[4:].partition("\n---\n")
    if not separator:
        return {}
    result = {}
    for line in frontmatter.splitlines():
        key, colon, value = line.partition(":")
        if colon:
            result[key.strip()] = value.strip().strip("\"'")
    return result


def check(root: Path = ROOT, vault: Path = VAULT, *, include_adapters: bool = True) -> list[str]:
    errors: list[str] = []

    def require(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    required = [
        "00 Home.md",
        "10 Design/Feature Index.md",
        "10 Design/Diagrams/Diagram Index.md",
        "20 Delivery/Backlog.md",
        "30 Agents/Agent Index.md",
        "90 Workflow/Working Agreement.md",
        "90 Workflow/Docs Bridge.md",
        "90 Workflow/GitHub Setup.md",
        "90 Workflow/Agent Clients.md",
    ]
    required += [
        f"40 Templates/{name}.md"
        for name in (
            "Template Guide", "Feature", "Epic", "Task", "Decisions",
            "Plan and Status", "Session", "Scratch",
        )
    ]
    for relative in required:
        require((vault / relative).is_file(), f"Missing vault file: {relative}")

    board_path = vault / "20 Delivery/Backlog.md"
    if not board_path.is_file():
        return errors
    board = board_path.read_text(encoding="utf-8")
    require(metadata(board_path).get("kanban-plugin") == "board", "Missing Kanban frontmatter")
    current = None
    columns: list[str] = []
    cards: dict[str, str] = {}
    for line in board.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            columns.append(current)
            require(current in COLUMNS, f"Unknown Kanban column: {current}")
        elif re.match(r"^- \[[ xX]\] ", line):
            links = WIKI.findall(line)
            require(bool(links), f"Card has no task link: {line}")
            if not links or current not in COLUMNS:
                require(current in COLUMNS, "Card outside a known column")
                continue
            target = links[0].split("|", 1)[0]
            task_path = vault / (target.removesuffix(".md") + ".md")
            require(task_path.is_file(), f"Card task missing: {target}")
            if not task_path.is_file():
                continue
            data = metadata(task_path)
            task_id = data.get("id", "")
            feature = data.get("feature", "")
            require(task_id not in cards, f"Duplicate card ID: {task_id}")
            cards[task_id] = current
            require(data.get("type") == "task", f"Card does not link to a task: {target}")
            require(bool(SLUG.fullmatch(feature)), f"Invalid feature code: {feature}")
            require(bool(re.fullmatch(re.escape(feature) + r"-T\d{3}", task_id)), f"Invalid task ID: {task_id}")
            require(task_path.stem == task_id, f"Task filename disagrees with ID: {target}")
            require(data.get("status") == COLUMNS[current], f"Task/board status disagreement: {task_id}")
            if current in ("Review", "Done"):
                require(bool(re.search(r"https://github\.com/[^/\s]+/[^/\s]+/pull/\d+", task_path.read_text(encoding="utf-8"))), f"No PR URL recorded for {current} task: {task_id}")
            require(f"[{feature}] {task_id} | " in line, f"Missing feature/task card label: {task_id}")
            require(f"#feature/{feature}" in line, f"Missing feature card tag: {task_id}")
            require((vault / f"10 Design/Features/{feature}/{feature}.md").is_file(), f"Missing design for {feature}")
            epic = data.get("epic", "")
            epic_path = vault / f"20 Delivery/Epics/{epic}.md"
            require(bool(re.fullmatch(re.escape(feature) + r"-E\d{2}", epic)), f"Invalid epic ID: {epic}")
            require(epic_path.is_file(), f"Missing epic: {epic}")
            if epic_path.is_file():
                epic_data = metadata(epic_path)
                require(epic_data.get("type") == "epic" and epic_data.get("id") == epic and epic_data.get("feature") == feature, f"Epic metadata mismatch: {epic}")
            if current in ("In Progress", "Review"):
                workspace = vault / f"30 Agents/{feature}"
                for name in ("Decisions.md", "Plan & Status.md", "Scratch.md"):
                    require((workspace / name).is_file(), f"Missing active workspace file: {feature}/{name}")
                require(bool(list((workspace / "Sessions").glob("*.md"))), f"Missing session output: {feature}")
                state_path = workspace / "Plan & Status.md"
                if state_path.is_file():
                    state = metadata(state_path)
                    require(state.get("task") == task_id and state.get("feature") == feature, f"Active handoff mismatch: {task_id}")
                    require(state.get("status") == "active", f"Active task has inactive workspace: {task_id}")
                    branch = data.get("branch", "")
                    require(bool(re.fullmatch(r"feature/" + re.escape(feature) + r"-[a-z0-9]+(?:-[a-z0-9]+)*", branch)), f"Invalid active branch: {branch}")
                    require(state.get("branch") == branch, f"Task/handoff branch mismatch: {task_id}")
    require(columns == list(COLUMNS), "Kanban columns missing, duplicated or out of order")
    active = [task_id for task_id, column in cards.items() if column in ("In Progress", "Review")]
    require(len(active) <= 1, f"Combined WIP limit exceeded: {active}")

    seen_ids: set[str] = set()
    for path in (vault / "20 Delivery/Tasks").glob("*.md"):
        task_id = metadata(path).get("id", "")
        require(task_id not in seen_ids, f"Duplicate task note ID: {task_id}")
        seen_ids.add(task_id)
        require(task_id in cards, f"Task note absent from board: {task_id}")

    # The user-created starter is intentionally outside the managed workflow.
    notes = [
        path for path in vault.rglob("*.md")
        if ".obsidian" not in path.parts
        and "doc" not in path.relative_to(vault).parts
        and path != vault / "Welcome.md"
    ]
    for path in notes:
        text = path.read_text(encoding="utf-8")
        # Documentation examples in code spans/fences are not live Obsidian links.
        prose = re.sub(r"```.*?```|`[^`\n]+`", "", text, flags=re.DOTALL)
        for link in WIKI.findall(prose):
            target = link.split("|", 1)[0]
            note, _, anchor = target.partition("#")
            target_path = vault / (note.removesuffix(".md") + ".md") if note else path
            if not target_path.is_file() and "/" not in note:
                matches = [candidate for candidate in notes if candidate.stem == note]
                if len(matches) == 1:
                    target_path = matches[0]
            require(target_path.is_file(), f"Broken wiki link in {path.relative_to(vault)}: {target}")
            if anchor and target_path.is_file():
                headings = {
                    match.group(1).strip()
                    for match in re.finditer(r"^#{1,6} (.+)$", target_path.read_text(encoding="utf-8"), re.MULTILINE)
                }
                require(anchor in headings, f"Missing heading in {path.relative_to(vault)}: {target}")

    for skill in ("focus-session", "git-workflow"):
        path = root / f".agents/skills/{skill}/SKILL.md"
        require(path.is_file(), f"Missing skill: {skill}")
        require(not (root / f".opencode/skills/{skill}/SKILL.md").is_file(), f"Duplicate client-specific skill copy: {skill}")
        if path.is_file():
            data = metadata(path)
            require(data.get("name") == skill and bool(data.get("description")), f"Invalid skill metadata: {skill}")
            fixture = root / f".agents/skills/{skill}/evals/evals.json"
            try:
                evals = json.loads(fixture.read_text(encoding="utf-8"))
                require(evals.get("skill_name") == skill and len(evals.get("evals", [])) >= 3, f"Missing review scenarios: {skill}")
            except (OSError, ValueError) as exc:
                errors.append(f"Invalid skill scenarios: {skill}: {exc}")

    contract = root / "AGENTS.md"
    require(contract.is_file(), "Missing portable AGENTS.md contract")
    if contract.is_file():
        text = contract.read_text(encoding="utf-8")
        for skill in ("focus-session", "git-workflow"):
            require(f".agents/skills/{skill}/SKILL.md" in text, f"Contract missing canonical skill path: {skill}")
            require(f".opencode/skills/{skill}" not in text, f"Contract references legacy OpenCode path for shared skill: {skill}")
    require((root / "docs/workflow/agent-clients.md").is_file(), "Missing agent client guide")
    try:
        template_config = json.loads((vault / ".obsidian/templates.json").read_text(encoding="utf-8"))
        require(template_config.get("folder") == "40 Templates", "Wrong Obsidian template folder")
    except (OSError, ValueError) as exc:
        errors.append(f"Invalid template configuration: {exc}")

    # The shared workflow does not require an editor adapter or its configuration.
    if not include_adapters or not (root / "opencode.json").is_file():
        return errors

    for command in ("focus-session", "git-workflow", "handoff"):
        path = root / f".opencode/commands/{command}.md"
        require(path.is_file(), f"Missing command: {command}")
        if path.is_file():
            require(bool(metadata(path).get("description")), f"Missing command description: {command}")
            require("$ARGUMENTS" in path.read_text(encoding="utf-8"), f"Missing command argument slot: {command}")
            require(".agents/skills/" in path.read_text(encoding="utf-8"), f"Command missing canonical skill reference: {command}")

    try:
        config = json.loads((root / "opencode.json").read_text(encoding="utf-8"))
        require(config.get("$schema") == "https://opencode.ai/config.json", "Missing OpenCode schema declaration")
        require(".agents/skills" in config.get("skills", {}).get("paths", []), "OpenCode does not register canonical skills")
        rules = config["permission"]["bash"]

        def action(command: str) -> str:
            result = "ask"
            for pattern, value in rules.items():
                if fnmatch.fnmatchcase(command, pattern):
                    result = value
            return result

        cases = {
            "git status --short": "allow",
            "git diff --check": "allow",
            "git diff --output=/tmp/output": "ask",
            "git fetch origin": "ask",
            "git pull --ff-only": "ask",
            "git switch -c feature/workflow-foundation": "ask",
            "git add -- AGENTS.md": "ask",
            "git commit -m 'workflow | Save handoff'": "ask",
            "git push -u origin feature/workflow-foundation": "ask",
            "gh pr create --base main --head feature/workflow-foundation": "ask",
            "gh pr create --dry-run": "ask",
            "gh pr merge 1 --merge": "ask",
            "git push --force": "deny",
            "git push --force-with-lease": "deny",
            "git push --force-if-includes": "deny",
            "git push -f origin HEAD": "deny",
            "git push -vf origin HEAD": "deny",
            "git clean -fd": "deny",
            "git reset --hard HEAD": "deny",
            "git commit --amend": "deny",
            "git rebase origin/main": "deny",
            "git -c core.hooksPath=/dev/null commit": "deny",
            "git commit --no-verify": "deny",
            "gh pr merge 1 --admin": "deny",
            "git push origin HEAD:main": "deny",
            "python some_unknown_script.py": "ask",
            "bash -c 'git push --force'": "deny",
        }
        for command, expected in cases.items():
            require(action(command) == expected, f"Unsafe permission decision: {command}: {action(command)} != {expected}")
        edit_rules = config["permission"]["edit"]
        require(edit_rules.get(".git/**") == "deny", "Git metadata edits are not denied")
        require(edit_rules.get(".agents/**") == "ask", "Canonical skill edits do not require approval")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Invalid local configuration: {exc}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core-only", action="store_true", help="Validate only the client-independent workflow, without editor adapters")
    args = parser.parse_args()
    errors = check(include_adapters=not args.core_only)
    foundation = VAULT / "20 Delivery/Tasks/workflow-T001.md"
    preserve_readme = foundation.is_file() and metadata(foundation).get("status") in ("in-progress", "review")
    if preserve_readme:
        # Read-only Git query for this foundation task's explicit preservation requirement.
        result = subprocess.run(
            ["git", "show", "HEAD:README.md"], cwd=ROOT, capture_output=True, check=False,
        )
        if result.returncode:
            errors.append("Cannot inspect README baseline in Git")
        elif (ROOT / "README.md").read_bytes() != result.stdout:
            errors.append("README differs from HEAD; this foundation task must preserve it")
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: vault structure, board/task metadata, WIP, handoffs and wiki links")
    print("PASS: canonical skills, portable contract, review fixtures and template JSON")
    if not args.core_only and (ROOT / "opencode.json").is_file():
        print("PASS: optional OpenCode adapter, commands and representative permission decisions")
    if preserve_readme:
        print("PASS: README unchanged against HEAD")
    print("Not checked: live client/UI behavior, native permission enforcement, full adapter schemas, GitHub login/PR/protection")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
