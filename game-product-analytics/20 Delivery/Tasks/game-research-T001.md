---
type: task
id: game-research-T001
feature: game-research
epic: game-research-E01
status: blocked
branch: feature/game-research-mvp
---

# game-research-T001 | Build a three-game local pilot report

Feature: [[10 Design/Features/game-research/game-research]] · Epic: [[20 Delivery/Epics/game-research-E01]]
Handoff: [[30 Agents/game-research/Plan & Status]]

## Goal and scope

Run a thin local path from a supplied game list to a report useful for an art-direction decision. For the pilot, pick three real Steam app IDs: one close comparable, one adjacent visual reference, and one additional comparable. Exercise missing data with a real example or an offline fixture. Manually sourced gameplay screenshots and market values are acceptable for this pilot if source and collection time are recorded.

Reuse the existing review client and local Ollama integration where practical. Run a small text sample and test the local vision model on a few known screenshots. If vision is unavailable or the results are unusable, capture the outcome and use manual labels to finish the pilot. Save the pilot inputs and outputs locally in a simple format; T002 owns the durable study store.

## Acceptance and verification

- [x] A documented local command or short command sequence generates a report for the agreed three games from local study inputs. An offline test renders another study by changing only its inputs.
- [x] The report shows a gameplay screenshot with a source and label provenance, review themes linked to actual source excerpts with sample counts, and basic market fields with explicit missing values. Steam review totals and analyzed counts are separate.
- [x] Check the report manually against its sources, record the vision model outcome, and name at least one visual difference worth testing in the prototype. An offline run using saved input or a fixture verifies that missing fields do not prevent rendering.
- [x] The existing single-game CLI and API still work with their current inputs. Record relevant checks, implementation notes, and the final handoff.

## Planning handoff

- **Next session is preparation.** Confirm the three games, the first art question, one market region, and a local vision candidate. Save project-specific details only as private local inputs. Use the existing review code and a neutral pilot fixture before designing another storage or orchestration layer.
- At initial planning, [[20 Delivery/Tasks/workflow-T001|workflow-T001]] owned focus. The user has now approved pausing it and starting the pilot on a separate branch; see [[30 Agents/workflow/Sessions/2026-11-30-01]].
- After scope, branch, and task readiness are confirmed, initialize the feature workspace from [[40 Templates/Template Guide]]. Record the agreed inputs, local command, actual results and next action there. Do not move the card to In Progress before the focus and branch gates are met.
- Planning checks passed: `python3 scripts/check_workflow.py --core-only` and `git diff --check`; the new notes were also checked directly for whitespace and the design's repository-relative links. The pilot has not run. The planning notes are local and have not been staged or published.
- 2026-11-30 start: the user confirmed the private pilot inputs and approved creating `feature/game-research-mvp` in a separate worktree from `e30a190`, verified against `origin/main`. The branch is ready, and this task is now the sole active card. The workflow foundation remains in its original worktree.

## Out of scope

Full-size collection, durable database, generic orchestrator, hosted model calls, and server deployment.

Local acceptance evidence: [[30 Agents/game-research/Sessions/2026-12-01-01]]. PR and merge pending. On 2026-12-22 the user explicitly paused this task for [[20 Delivery/Tasks/game-research-T007]]. Preserve the isolated, uncommitted pilot files and resume publication only with renewed focus and per-command approvals.
