---
type: agent-state
feature: workflow
task: workflow-T001
status: paused
branch: feature/workflow-foundation
updated: 2026-12-26
---

# workflow | Plan & Status

Task: [[20 Delivery/Tasks/workflow-T001]]
Decisions: [[30 Agents/workflow/Decisions]]
Latest session: [[30 Agents/workflow/Sessions/2026-12-26-01]]

## Ownership and checkpoint

- Owner: none while paused; any client's next agent can resume from this workspace after explicit focus approval. No client session ID is required.
- Branch: `feature/workflow-foundation`.
- Last checkpoint commit: `41365de` (pre-workflow baseline; this work is not committed yet).
- Remote `main`: `e30a190` verified through `git ls-remote --heads origin`; baseline commit `41365de` has not reached the remote either.
- PR: not created.
- Cross-computer readiness: pending this foundation commit, push and PR. Private study `1b64115` is on the user's NAS; pilot `066993f` is on GitHub `feature/game-research-mvp`. The shared laptop guide is `docs/workflow/laptop-continuation.md`.
- Publication: user explicitly approved extending T007 to publish this foundation. Per-command staging, commit, PR creation and merge still require their own approvals.

## Bounded plan

1. Completed: inspect Docs Bridge and existing Obsidian/OpenCode setup.
2. Completed: create design/delivery/agent structure and templates.
3. Completed: create client-independent English skills in `.agents/skills/`, optional OpenCode adapters and nearby implementation/client docs.
4. Completed: validate shared workflow, optional adapter, portability without OpenCode files and actual Codex discovery. Earlier behavior reasoning reviews remain recorded in session history.
5. Paused: native Zed UI confirmation, user review and per-command publication approvals remain pending. OpenCode restart/menu confirmation is optional for users of that adapter.
6. Pending: verify PR merge before marking Done.

## Current state

Foundation files are prepared locally. Official GitHub CLI 2.102.0 is installed locally with the SHA-256 matching the official release metadata. GitHub authentication and repository access were verified after restart under `Arkadiy915ggo` using the local keyring; Git's SSH read access also works.

- `python3 scripts/check_workflow.py`: passed (structure, links, metadata, combined WIP, policy cases, README preservation).
- `python3 scripts/check_workflow.py --core-only`: passed without requiring an editor adapter.
- Portability regression tests: passed with OpenCode files absent, and with a broken adapter excluded from shared validation.
- `python3 scripts/check_codex_skills.py`: actual Codex 0.145.0 discovery found both canonical project skills. Only initialization and `skills/list` were requested; no agent generation or Git operation was requested.
- Published OpenCode JSON Schema validation: passed via Python `jsonschema`.
- Skill Creator `quick_validate.py`: both skills passed.
- Six isolated workflow-checker cases: passed (valid baseline, state mismatch, two active tasks, Review without PR, broken link and a late allow-rule regression).
- Six read-only skill reasoning scenarios: passed after clarifications. These are not live OpenCode tests or model benchmarks.
- `git diff --check`: passed. README and product-direction content remain unchanged.
- Ignore checks: local plugin state, `doc/` and Docs Bridge trash are excluded; portable template config remains eligible for Git.
- Historical 2026-10-07 verification: OpenCode loaded the previous skill location. Skills have now moved to `.agents/skills/`; its adapter registers that path and needs another restart to refresh loaded config. Commands remain optional wrappers; no second skill copy exists.
- Zed 1.23.2 is installed. Current official docs support repository `AGENTS.md` and direct-child `.agents/skills/` in a trusted worktree. No higher-precedence project instruction file was found. Actual Zed UI discovery has not been inspected.
- Opik MCP responded successfully to a minimal read-only request.
- Live GitHub checks: repository is public, current user has ADMIN access, default branch is `main`, branch protection is off and the ruleset list is empty. No PR exists for `feature/workflow-foundation`.

## Blockers and remaining approvals

- GitHub authorization is complete. Do not print or copy credentials into project context.
- For native Zed, trust this repository and confirm both skills in AI > Skills. For Codex, actual discovery is verified; natural-language or `$focus-session` invocation is available. Other agents can read the canonical skill files directly.
- Native approval enforcement must be configured in the executing client. OpenCode users should restart after the new `skills.paths` setting; its slash commands are not a shared-workflow prerequisite. No native permission bypass/force test was executed.
- Docs Bridge is not installed in this vault; the user plans to connect it.
- `main` has no server-side protection; applying a ruleset requires separate scope/command approval.
- No server-side branch protection approval. Individual publication commands are approved one at a time; do not reuse prior approvals for a later command.

## Next action

Stage the reviewed foundation files without `Welcome.md`, commit `workflow | Establish the delivery workflow`, then publish the branch and prepare a real PR for `workflow-T001`. Inspect actual PR checks before requesting merge. The separately approved T007 documentation follows in its own commit/PR on `feature/game-research-mvp`. See [[30 Agents/workflow/Sessions/2026-12-26-01]] for transport evidence and remaining client checks.

## Working tree handoff

Baseline untracked files: `opencode.json`, the vault's local `.obsidian/` and starter `Welcome.md`. The workflow changes include `opencode.json`; local Obsidian state is ignored except the portable template-folder setting. Inspect `git status --short` for the actual new files; do not stage the entire vault blindly.

Workflow outputs: `.github/pull_request_template.md`, canonical `.agents/skills/`, optional `.opencode/commands/` and `opencode.json`, `AGENTS.md`, `docs/workflow/implementation.md`, `docs/workflow/agent-clients.md`, `scripts/check_workflow.py`, optional `scripts/check_codex_skills.py`, `scripts/tests/test_workflow_portability.py`, vault folders `10 Design/`, `20 Delivery/`, `30 Agents/`, `40 Templates/`, `90 Workflow/`, `00 Home.md` and `.obsidian/templates.json`. Modified tracked files: `.gitignore` and the vault's existing `Документация.md` navigation. The user's starter `Welcome.md` is not an intended foundation commit file. Nothing has been staged, committed or pushed for this task. The old `.opencode/skills/` files were moved, not duplicated; historical session references describe their location at that time.
