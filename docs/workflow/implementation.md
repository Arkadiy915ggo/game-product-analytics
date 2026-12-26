# Delivery Workflow Implementation

## Components

- `AGENTS.md`: portable behavioral contract for agents reading the repository.
- `.agents/skills/focus-session/SKILL.md`: shared one-task focus, scope checkpoints, context and handoff.
- `.agents/skills/git-workflow/SKILL.md`: shared approval-per-write Git/GitHub workflow.
- `docs/workflow/agent-clients.md`: Codex, Zed, OpenCode and manual-file discovery/invocation.
- `.opencode/commands/`: optional OpenCode shortcuts to the canonical skills.
- `opencode.json`: optional OpenCode adapter; canonical skill paths, existing Opik MCP and project command permissions.
- `.github/pull_request_template.md`: task/feature traceability, actual validation and handoff.
- `scripts/check_workflow.py`: read-only workflow integrity and command-policy checks.
- `scripts/check_codex_skills.py`: optional actual Codex discovery probe, without an agent turn or model request.

## Vault organization

```text
game-product-analytics/
  00 Home.md
  10 Design/
    Feature Index.md
    Features/<feature>/<feature>.md
    Diagrams/
  20 Delivery/
    Backlog.md
    Epics/<feature>-E01.md
    Tasks/<feature>-T001.md
  30 Agents/<feature>/
    Decisions.md
    Plan & Status.md
    Sessions/YYYY-MM-DD-NN.md
    Scratch.md
  40 Templates/
  90 Workflow/
  doc/                         # generated locally; ignored by Git
```

Kanban cards are Markdown task links. The board owns ordering/state; task notes repeat status for inspection. The checker rejects conflicting metadata rather than repairing it. In Progress plus Review has a combined WIP limit of one; an idle board is allowed. Blocked work needs explicit permission before another task starts.

## Shared contract and client adapters

Codex, native Zed Agent and OpenCode use the same `AGENTS.md`, `.agents/skills/`, board and handoff notes. Natural-language invocation and direct reading work without OpenCode commands or MCP. There is one skill copy, in the flat project `.agents/skills/` layout. Native command permissions must be configured in the executing client; this repository does not silently install machine-global Codex/Zed settings.

### OpenCode adapter command policy

Shell commands default to `ask`. Only a small list of exact read commands is automatically allowed, so extra options such as `git diff --output ...` do not inherit a broad read allowance. Writing commands, unknown commands, scripts and interpreters prompt by default. Conservative patterns deny force forms and destructive operations. Direct `.git` editing is denied; editing policy/skill/contract files prompts.

This also means some benign test or read commands will ask for approval. The tradeoff is deliberate: generic scripts can mutate Git without saying `git` in the command text. Do not expand interpreter permissions into a broad allowlist just to remove prompts.

OpenCode wildcard rules use the last matching rule. These rules apply after restarting OpenCode in normal approval mode. Auto-approve, **always** session grants, permissive agent overrides, external tools and other clients can change the effective boundary. The configuration is not an OS sandbox and does not implement server-side branch protection.

## Feature documentation conventions

For a new implementation feature, put Markdown in its owning code folder (for example `src/game_product_analytics/<feature>/docs/implementation.md`). Cover actual behavior, interfaces, setup, error cases, limitations and validation. Link the original repository-relative path from the feature design. Do not restructure existing runtime code just to create a documentation folder.

This foundation spans project tooling rather than one Python module, so its implementation docs live here in `docs/workflow/`. Docs Bridge mirrors it to `doc/docs/workflow/implementation.md` while preserving source hierarchy.

## Validation and setup

```bash
python3 scripts/check_workflow.py --core-only
python3 scripts/check_workflow.py
git diff --check
gh --version
gh auth status
```

Use your local Python 3 executable. The checker has no third-party dependencies. Its README-preservation check applies while `workflow-T001` is active, not to future tasks that explicitly change README.

The shared checker verifies board/task/feature/epic consistency, active workspace presence, real vault wiki-link targets/anchors, templates, canonical skills, contract references and README preservation against HEAD. `--core-only` skips client adapters completely. Without it, an existing OpenCode adapter is also checked for command references, JSON syntax and representative permission decisions. The checker never repairs state or executes the policy test commands.

Live agent behavior, Obsidian UI rendering, GitHub login/PR/merge, server-side protection and full OpenCode schema validation require separate checks. Skill review scenarios are stored under each skill's `evals/evals.json`; they are review fixtures, not claimed model benchmark results.

After cloning on another computer, open the repository in your chosen agent client and read `AGENTS.md`. Install Obsidian plugins and GitHub CLI locally as needed; initialize Docs Bridge with source `..` and mirror `doc`. Follow `agent-clients.md` for discovery, trust and client-specific permissions. Obtain approvals before fetching/switching to the feature branch. Read the current task and its four-layer context, then reconcile actual Git state before implementing.
