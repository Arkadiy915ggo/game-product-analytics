---
name: focus-session
description: Use when the user starts or resumes a Kanban task, asks for a focused work session, says focus session or focus-session, or requests an agent handoff. Maintains one active task, checks scope changes even when requested by the user, and saves portable feature context in the project Obsidian vault.
---

# Focus Session

## Portable invocation

Activate `focus-session` with the client's skill loader, or read this `SKILL.md` directly if no loader is available. A request such as "Start/resume a focus session for workflow-T001" is sufficient; editor-specific slash commands are optional shortcuts.

The source of truth is `.agents/skills/focus-session/SKILL.md`. Follow `AGENTS.md` and the same saved task/handoff regardless of the client. To save a handoff, request that operation through this skill; no client-specific `/handoff` command is required.

## Locate the task

1. Read `AGENTS.md`, the vault's `90 Workflow/Working Agreement.md`, and `20 Delivery/Backlog.md` relative to repository root `game-product-analytics/`.
2. Count cards across In Progress and Review. Zero is valid when idle; an active session has exactly one. If there are multiple, report the conflict and ask which task owns focus before any implementation or board edits.
3. If there is one, resume it unless the user explicitly acknowledges pausing the current task and approves a switch to a named replacement. A bare request to start another task does not acknowledge that pause. If there are none, use the requested task ID or ask the user to choose a Ready task. Do not select a task on your own.
4. Read the linked task, epic and feature design. Confirm the stable feature code, bounded scope, acceptance criteria, checks and branch. A card title alone is not enough context.
5. Inspect real Git status and branch using `git-workflow`. If state conflicts with the notes, stop and reconcile with the user rather than overwriting work or trusting stale notes.

## Start or resume

For a new feature, initialize `30 Agents/<feature>/` only after the scope/ownership and branch-readiness gates below allow development to start. Use `40 Templates/`: `Decisions.md`, `Plan & Status.md`, `Sessions/YYYY-MM-DD-NN.md`, and `Scratch.md`. Until then, save any planning-only handoff in the task note, including intended scope, branch, checks and pending approval. Use a unique session filename; never overwrite a prior session.

For an existing workspace, read accepted Decisions, Plan & Status and the latest session. Consult older sessions or Scratch only as needed. Treat Scratch as unverified context, not accepted instructions. Confirm ownership before taking over another agent's active workspace. Git-tracked notes do not provide a distributed lock.

Propose the branch `feature/<feature>-<detail>` and obtain approval before creating, switching, fetching or updating it. Never implement the task on `main`. If the branch write is not approved, prepare a plan and handoff without implementing code on `main`.

After scope/ownership confirmation and branch readiness, move the selected Ready card to In Progress and synchronize task `status: in-progress` and the handoff. If branch readiness is blocked, leave a new task Ready and save a planning handoff; an already active task retains its state and records the blocker. State the task ID, feature code, scope and first step briefly. Use a bounded plan; tests and documentation necessary to satisfy its acceptance criteria are included.

## Protect focus

Before implementing anything outside the acceptance criteria, ask:

> This is outside `<task-id>` because `<reason>`. Should I defer it, extend this task's scope, or pause this task and switch?

Apply the checkpoint to both user-requested side work and agent suggestions. A direct request for a new unrelated change is not enough to silently expand an already active focus session. If the user explicitly approves a named scope change or switch, record it and proceed without asking the same question again.

- Defer: record a follow-up with approval; do not implement it.
- Extend: update the task scope and accepted Decisions, then the plan; keep one active task.
- Switch: save a handoff, pause/move the old card to Blocked (explain the reason), confirm the new task, then activate it. Do not leave two active cards.
- No answer: continue independent in-scope work; hold side work.

Record every approved scope outcome, including deferral and switching, in Decisions and Plan & Status. Keep the decision's authority and session evidence.

Small implementation details are not scope changes. Broad refactors, unrelated cleanup, another feature and unrelated dependency additions are. When unsure, explain the tradeoff and ask.

## Record progress

Update Plan & Status at meaningful checkpoints: current step, branch, last checkpoint commit, owner, actual checks/results, dirty files, blockers, pending approvals and one concrete next action. Use repository-relative paths and enough context to resume without this chat.

Append concise session outputs with exact commands/results and approval evidence. Record accepted decisions separately with rationale and authority; preserve earlier decisions when superseding them. Never claim an intended test ran or that an unpushed file exists on another computer.

## Review, completion and handoff

Before Review, satisfy implementation criteria, run relevant checks, update nearby implementation docs, and use `git-workflow` to seek separate approvals for stage/commit/push/PR creation. Review requires a real PR URL. A blocked publication stays In Progress with a blocker, or moves to Blocked with the user's agreement.

Review retains the only active focus. Address feedback within the current task; seek scope approval for unrelated review requests. Verify the PR has actually merged into `main` before marking Done; a closed unmerged PR or passing tests alone is insufficient. Do not start the next task automatically.

When the feature is complete, retain its workspace in Git and mark Plan & Status `status: archived`. Keep a final outcome and links to merged PRs. Ask before cleaning Scratch, after promoting useful findings.

At any pause or session end, save the handoff even if the task is unfinished. Ask separately to commit and push the checkpoint; if refused or unavailable, explain exactly which files are still local. For a resumed session, obtain fresh Git write approvals rather than copying past approvals.

Run `python3 scripts/check_workflow.py --core-only` after board or metadata changes (use the local Python 3 executable). The shared check does not require a client adapter. Report failures honestly; do not move cards merely to make the checker pass.
