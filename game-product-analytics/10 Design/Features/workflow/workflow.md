---
type: feature
feature: workflow
status: in-progress
---

# workflow | Delivery and agent workflow

## Problem and outcome

Design, task tracking and agent context need a shared structure so a different agent on another computer can continue a bounded task without reconstructing a private conversation.

## Scope

- Feature/epic/task design and a Markdown-backed Kanban board.
- Four-layer portable agent context and reusable templates.
- English focus-session and Git workflow skills with explicit scope and Git approval checkpoints.
- A single shared `AGENTS.md` / `.agents/skills/` core for Codex, Zed, OpenCode or direct file-reading agents; client commands are optional adapters.
- Feature branches, task-tagged commits and PR-based integration.
- Nearby implementation documentation, shown through a machine-local Docs Bridge mirror.

## Acceptance

- One active task at a time, including Review.
- Another agent can identify the branch, plan, accepted decisions, actual results and next action.
- Git writes require approval and force operations are denied by the configured command policy.
- GitHub CLI is installed; user authentication and live PR/merge verification are explicitly tracked until completed.

## Epic and diagrams

- [[20 Delivery/Epics/workflow-E01]]
- [[10 Design/Diagrams/Diagram Index]]

## Agent workspace

- [[30 Agents/workflow/Plan & Status]]
- [[30 Agents/workflow/Decisions]]

## Implementation documentation

Source: `docs/workflow/implementation.md` (repository-relative). Once Docs Bridge is initialized, open `doc/docs/workflow/implementation.md` in the vault. The mirror is not committed.

Client compatibility: `docs/workflow/agent-clients.md`; vault entry point [[90 Workflow/Agent Clients]].
