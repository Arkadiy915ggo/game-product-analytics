---
type: epic
id: game-research-E01
feature: game-research
status: backlog
---

# game-research-E01 | Local Steam research MVP

Feature: [[10 Design/Features/game-research/game-research]]

## Outcome

Run a real study locally and produce a report that supports an art direction shortlist, using review evidence, genre-based visual comparison, and basic market context.

## Tasks and dependencies

| Task | Result | Depends on |
| --- | --- | --- |
| [[20 Delivery/Tasks/game-research-T001|T001 — Pilot report]] | One report on three real games, with both analysis paths exercised. | Agreed focus and usable development base. |
| [[20 Delivery/Tasks/game-research-T002|T002 — Local storage and replay]] | Reopen a saved study and rebuild reports without external calls. | T001 |
| [[20 Delivery/Tasks/game-research-T003|T003 — Review analysis]] | Cite checked review evidence and report actual coverage. | T002 |
| [[20 Delivery/Tasks/game-research-T004|T004 — Visual gallery]] | Compare screenshots by genre and preserve reviewed labels. | T002; schedule after T003 unless the user chooses otherwise. |
| [[20 Delivery/Tasks/game-research-T005|T005 — Full local report]] | Final study of roughly 12–20 games, market comparison and art shortlist. | T003 and T004 |
| [[20 Delivery/Tasks/game-research-T007|T007 — Review a broader visual and market study]] | Private research run and evaluation of a report design, separate from product implementation. | Approved local inputs and delegated public-source acquisition |

## Completion

- Both analysis paths use real Steam data and expose example evidence and missing data in the final report.
- The same saved inputs can be opened locally, including from a restored copy in a different directory.
- The developer can identify two or three candidate art directions and a next test for their prototype.
- Each required task meets the project's completion rules. Private-server deployment is tracked separately in [[20 Delivery/Epics/game-research-E02]].
