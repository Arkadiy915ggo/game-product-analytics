---
type: task
id: game-research-T003
feature: game-research
epic: game-research-E01
status: backlog
branch: feature/game-research-mvp
---

# game-research-T003 | Make review themes traceable and comparable

Feature: [[10 Design/Features/game-research/game-research]] · Epic: [[20 Delivery/Epics/game-research-E01]]

## Goal and scope

Separate Steam review collection and sampling from theme extraction. Migrate the review adapter from `/appreviews` to the [documented GetAppReviews endpoint](https://partner.steamgames.com/doc/webapi/IUserReviewsService#GetAppReviews), preserving the existing single-game CLI/API inputs and output behavior. Capture the effective date, language, purchase-type and other selection filters, and distinguish store totals from the theme sample.

## Acceptance and verification

- [ ] Normalize and deduplicate by review ID; record counts for fetched, selected and actually analyzed reviews. Use the same selection and theme rules across comparable games; label incomplete and keyword-fallback results explicitly.
- [ ] Each reported theme has per-game counts from distinct analyzed reviews, source IDs and verifiable excerpts. Reject unknown review IDs or unsupported quotes from model output.
- [ ] Check fixtures for response parsing, filters, empty and duplicate input, and partial model output. Check a small live sample locally and manually verify selected citations and denominators.

Dependency: [[20 Delivery/Tasks/game-research-T002]]. A broad topic discovery platform and historical monitoring are out of scope.

PR and completion evidence: pending.
