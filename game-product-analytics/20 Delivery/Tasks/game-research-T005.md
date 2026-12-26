---
type: task
id: game-research-T005
feature: game-research
epic: game-research-E01
status: backlog
branch: feature/game-research-mvp
---

# game-research-T005 | Complete the local research report

Feature: [[10 Design/Features/game-research/game-research]] · Epic: [[20 Delivery/Epics/game-research-E01]]

## Goal and scope

Run both analysis paths on roughly 12–20 selected games. Add comparable market snapshots from Steam: release date, Early Access, price/currency/region, discount, review totals and positive share, and current concurrent players. Support manually sourced sales or wishlist estimates where available. Present the review evidence, gallery and market comparison in a local report.

## Acceptance and verification

- [ ] Market values have sources, observation dates and explicit missing values. Keep estimates separate from observed figures and include a range when the source provides it. Count once per game and separate direct comparables from adjacent references.
- [ ] Review the report against a sample of screenshots, quotes, and market values. Summarize the sample limits and shortlist two or three art directions with concrete references and a prototype test.
- [ ] Rerender from the same saved run without refetching or returning to the model. Verify the report export contains only the material intended for sharing.

Dependencies: [[20 Delivery/Tasks/game-research-T003]] and [[20 Delivery/Tasks/game-research-T004]]. Market forecasting, causal claims, automated paid-data integrations, and remote access are out of scope.

PR and completion evidence: pending.
