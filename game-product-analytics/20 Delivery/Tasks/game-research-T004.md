---
type: task
id: game-research-T004
feature: game-research
epic: game-research-E01
status: backlog
branch: feature/game-research-mvp
---

# game-research-T004 | Build the visual reference gallery

Feature: [[10 Design/Features/game-research/game-research]] · Epic: [[20 Delivery/Epics/game-research-E01]]

## Goal and scope

Use the pilot to define a short rubric with examples and clear unknown cases. Save comparable gameplay screenshots and render a static HTML gallery grouped by genre or study tags. Keep game-level profiles distinct from per-image observations.

## Acceptance and verification

- [ ] Display the image source, game, study group, and label status. Distinguish gameplay, promotional images and unknown image type; make missing or insufficient imagery visible.
- [ ] Apply the rubric with a local vision model where useful and allow manual labels or corrections. Preserve the model result alongside corrections.
- [ ] Review a small fixed set of frames from different games and record disagreements, ambiguous labels and rubric changes. Verify that the gallery can be generated from saved inputs and still opens after moving its output directory.

Dependency: [[20 Delivery/Tasks/game-research-T002]]. Embeddings, image similarity search, gameplay video, and an annotation web application are out of scope.

PR and completion evidence: pending.
