---
type: task
id: workflow-T001
feature: workflow
epic: workflow-E01
status: blocked
branch: feature/workflow-foundation
---

# workflow-T001 | Set up the delivery and agent workflow

Feature: [[10 Design/Features/workflow/workflow]]
Epic: [[20 Delivery/Epics/workflow-E01]]
Handoff: [[30 Agents/workflow/Plan & Status]]

## Scope

Create vault navigation, design/delivery/agent templates, the Kanban board, shared English skills in `.agents/skills/`, a client-independent agent contract, optional OpenCode shortcuts/permissions, nearby workflow/client documentation and a PR template. Support Codex and Zed discovery or direct file-reading invocation. Install the official GitHub CLI in the user's local bin. Prepare Docs Bridge instructions using the existing plugin.

## Out of scope

Product feature implementation, translating existing research, changing the project README, installing or modifying Docs Bridge, and changing GitHub branch protection without a separate approval.

## Acceptance criteria

- [x] Vault structure, task links and Kanban state pass the workflow checker.
- [x] Four handoff layers and reusable templates exist.
- [x] Canonical skills and handoff can be read directly by another agent; no OpenCode command or adapter is required.
- [x] Codex discovers both canonical project skills through its actual loader.
- [ ] Native Zed skills/instructions are confirmed in a trusted worktree UI (documented paths and formats already match).
- [x] OpenCode configuration is schema-valid; policy checks confirm Git writes ask and force flags deny.
- [x] Official GitHub CLI is installed and its checksum verified; authentication requirements are documented.
- [ ] User has reviewed the structure and remaining machine-local setup steps.
- [ ] Approved changes are committed, pushed, and merged into `main` through a PR.

## Checks

- `python3 scripts/check_workflow.py --core-only`
- `python3 scripts/check_workflow.py` (optional adapter validation)
- `git diff --check`
- GitHub CLI `--version` and `auth status`.
- Actual client skill discovery and PR flow; optional OpenCode shortcuts after its restart.

Static and isolated checks passed using `python3` on this computer. Six skill reasoning scenarios passed; they do not establish live agent/tool enforcement. Actual evidence is recorded in [[30 Agents/workflow/Sessions/2026-10-07-01]].

After restart, both project skills loaded through the real skill tool; GitHub keyring login, repository API access, Git SSH read access and Opik MCP were verified. Schema/workflow/ignore checks passed again. The three command files are valid; their menu registration and live UI invocation still need user confirmation. Remote `main` has no protection rules, Docs Bridge is not installed, and there is no feature PR. See [[30 Agents/workflow/Sessions/2026-10-07-02]].

Client portability correction: both skills now have a single source in `.agents/skills/`, with direct-read invocation and shared `AGENTS.md`. Codex's actual loader found both; shared checks pass without OpenCode files. Native Zed paths/formats are documented and compatible; UI confirmation remains pending. OpenCode shortcuts and their post-migration restart are optional adapter concerns. See [[30 Agents/workflow/Sessions/2026-10-08-01]].

## PR

Not created. On 2026-11-30 the user approved pausing this task to prioritize `game-research-T001` on a separate branch. The workflow work remains local. See the [[30 Agents/workflow/Plan & Status|handoff]] for the checkpoint and remaining review steps. Resume with explicit focus approval before preparing the workflow PR. Done requires verified merge.
