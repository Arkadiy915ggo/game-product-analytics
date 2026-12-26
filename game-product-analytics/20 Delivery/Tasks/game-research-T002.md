---
type: task
id: game-research-T002
feature: game-research
epic: game-research-E01
status: backlog
branch: feature/game-research-mvp
---

# game-research-T002 | Persist and replay local research runs

Feature: [[10 Design/Features/game-research/game-research]] · Epic: [[20 Delivery/Epics/game-research-E01]]

## Goal and scope

Use the pilot to define a small versioned SQLite schema for studies, inputs and runs. Keep image and raw asset files in a configurable local directory with relative paths. Distinguish private study notes and corrections from public source data. Keep the existing disk cache separate from stored research.

## Acceptance and verification

- [ ] Persist and reopen a pilot run, with its source IDs, source timestamps, input snapshot and analysis configuration.
- [ ] Render from a saved run without calling Steam or Ollama. A different input, rubric or model creates a new result and leaves earlier results readable.
- [ ] Restore a consistent copy of the database and assets in another directory and reopen the same study. Validate with a temporary local store and a separately restored copy.

Dependency: [[20 Delivery/Tasks/game-research-T001]] and its saved pilot inputs. Document the actual schema and copy/restore procedure beside the implementation. Server deployment, PostgreSQL and accounts are out of scope.

PR and completion evidence: pending.
