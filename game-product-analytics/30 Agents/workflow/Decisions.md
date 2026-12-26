---
type: decisions
feature: workflow
---

# workflow | Decisions

## D001 — Separate design from implementation documentation

- Date: 2026-10-07
- Status: accepted
- Authority: user request
- Decision: design, diagrams, backlog and agent working context live in the vault; implementation documentation lives near its feature outside the vault and is mirrored by Project Docs Bridge.
- Rationale: maintain design visibility without duplicating the implementation source of truth.

## D002 — Completion and focus

- Date: 2026-10-07
- Status: accepted
- Authority: user confirmation
- Decision: Done requires PR merge into `main`; Review retains focus. Exactly one active task across In Progress and Review. Side work requires permission, regardless of who suggested it.

## D003 — Four-layer context and retained history

- Date: 2026-10-07
- Status: accepted
- Authority: user request and confirmation
- Decision: keep Decisions, Plan & Status, Sessions and Scratch. Archive the workspace in Git at feature completion. Clean Scratch only with approval after preserving useful findings.

## D004 — Approved Git writes and stable feature tags

- Date: 2026-10-07
- Status: accepted
- Authority: user request
- Decision: approve every writing Git/GitHub command; forbid force. Use `<feature> | <task-related subject>` commits and `feature/<feature>-<detail>` branches. Integrate into `main` through PRs.

## D005 — Local GitHub CLI and bootstrap branch

- Date: 2026-10-07
- Status: accepted
- Authority: user confirmation
- Decision: install official GitHub CLI in `~/.local/bin`; create `feature/workflow-foundation` for `workflow-T001`.
- Approval boundary: branch creation and CLI installation were approved. Commit, push, PR creation and merge need new separate approvals.

## D006 — One client-independent workflow core

- Date: 2026-10-08
- Status: accepted
- Authority: user correction within workflow-T001; portability was already the feature's intended outcome.
- Decision: move both canonical skills and their fixtures to `.agents/skills/`, retain `AGENTS.md` as the common contract, and make client commands optional wrappers. Support Codex/native Zed discovery and direct Markdown reading for other agents.
- Rationale: any agent on another computer should resume from repository-owned context without OpenCode-specific commands, plugins or session IDs.
- Consequence: native permission enforcement belongs to the actual executing client. OpenCode permission rules are not advertised as Codex/Zed enforcement. Keep one skill copy and document each client's loader, trust and approval boundaries.

## D007 — Pause the workflow task for the pilot

- Date: 2026-11-30
- Status: accepted
- Authority: user approved pausing `workflow-T001` and starting `game-research-T001` on a separate branch.
- Decision: move `workflow-T001` to Blocked and preserve its local working tree. Resume with explicit focus approval to prepare its PR; each Git write still needs its own approval.
- Rationale: let the pilot start independently without carrying unpublished workflow changes into the pilot branch.
