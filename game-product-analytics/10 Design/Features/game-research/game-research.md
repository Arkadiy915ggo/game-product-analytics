---
type: feature
feature: game-research
status: draft
---

# game-research | Local Steam research

## Outcome

Help a game developer pick two or three art directions to prototype and understand the position of comparable games on Steam. One study combines gameplay screenshots, player feedback, and a basic market comparison. An RTS study can be the first pilot; the feature should work for any study with compatible inputs. The report supports a shortlist and a concrete prototype test; it does not rank styles by expected sales.

## MVP plan and decisions

| Status | Decision | Rationale |
| --- | --- | --- |
| User requirement | Develop, store, and test the MVP locally. Move it to the private server in a separate follow-up. | The art decision should not depend on deployment. |
| User requirement | Include review analysis and visual analysis by genre. Add basic Steam market context. Allow for future sharing. | The first use is personal research, with possible collaborators later. |
| User requirement | Supply the study question, game list, and analysis criteria as local inputs. Keep private project references out of shared files. | A personal study is one use of the tool; it does not define the product. |
| Proposed baseline | Start with three games, then target 12–20 for the local study. Use explicit Steam app IDs and separate direct comparables from adjacent visual references. | A short, fixed list lets us check the method before collecting more data. |
| Proposed baseline | Keep a Python modular monolith, explicit workflow steps, local Ollama inference, SQLite for saved records, and a configurable file directory for assets. | Two analysis paths can reuse the same data without a generic workflow engine. |
| Proposed baseline | First share an explicit report export if needed. Keep private study data scoped by study ID; add authentication and per-study access before sharing the live application. | Report sharing and application access have different requirements. |

These are planning decisions, not implementation results. At development start, copy accepted decisions and their rationale into the feature's `30 Agents/` workspace using the existing templates. Record later changes there, with the reason and the approving user.

## Study workflow

1. Record the question and a fixed list of games with app IDs, genre/tag groups, and a reason for inclusion. Choose direct comparables for the market table; use adjacent genres for visual references without treating them as market equivalents.
2. Save three to five gameplay screenshots per game where available. Keep source links and distinguish gameplay from promotional images. Record camera angle, stylization, visual clutter, and apparent unit/building readability. Use `unknown` for unclear labels and allow a human correction. A screenshot cannot establish animation quality, performance, or in-play readability.
3. Use a documented date window, language, selection order, and per-game cap for reviews. Include positive and negative reviews where available. Show per-game theme counts out of the unique reviews actually analyzed. Keep review IDs and source excerpts for claims about graphics and gameplay. Treat review shares as sample results, not audience-wide rates.
4. Put release date, Early Access status, regional price and discount, total review count, positive share, and current concurrent players next to each comparable where available. Keep the Steam population count separate from the analyzed sample. Record source and observation time; distinguish missing, free, and zero. Import sales or wishlist estimates only when a source and date are available; keep estimates separate from observations and show a range if supplied. No inferred sales or wishlists from review counts or online.
5. Open a local HTML gallery/report. Compare visual directions and review evidence, then shortlist two or three styles and define a test in the same prototype scene (for an RTS, for example, spotting a selected unit type at normal zoom). Use the market table as context, not as evidence that an art style causes sales.

## Architecture instructions for implementation sessions

- Keep [`src/game_product_analytics/steam.py`](../../../../src/game_product_analytics/steam.py) as the Steam boundary, and reuse the text/provider code in [`src/game_product_analytics/llm.py`](../../../../src/game_product_analytics/llm.py). Keep acquisition, analysis, persistence and report rendering separate. Local CLI should run the study; retain the existing single-game CLI and FastAPI behavior.
- Build the pilot as a thin path through real data. Extract shared storage and small typed contracts once both paths have been exercised. Use `study_id`, stable source IDs, run IDs and relative asset paths. Do not treat the current expiring disk cache as research storage.
- Preserve the selected input snapshot, source and collection time, criteria version, and model/prompt identity. Make a changed input, model, or rubric a new result; keep older runs and human corrections traceable. Rendering a saved run should not need Steam or Ollama.
- Follow the project-agnostic research rule in [`AGENTS.md`](../../../../AGENTS.md). Keep credentials and study data outside version control. Separate private study inputs and notes from public source records, and keep the export scoped to explicitly selected material.
- Use local inference by default for this study, with a manual path for visual tagging when the local vision model is unavailable or unhelpful. Do not silently route study material to a hosted model.
- Defer a general DAG executor, dynamic module registry, embeddings, trend monitoring, accounts, and shared server execution. Revisit these when there is a specific scenario that needs them.

The [architecture discussion](../../../../docs/workflow/game-product-analytics-architecture.md) is background. This note defines the narrower MVP. Also see [[PRODUCT_DIRECTION|Product direction and Steam research]].

## Epics and order

- [[20 Delivery/Epics/game-research-E01|E01 — Local MVP]]: pilot → local persistence → review and visual analysis → real study and report.
- [[20 Delivery/Epics/game-research-E02|E02 — Private server follow-up]]: after the local MVP is accepted, check the current Homelab architecture and plan deployment separately.

## Starting a new session

Start at [[20 Delivery/Backlog|Backlog]] and open the task card. Each task note contains its scope, dependencies and verification. [[20 Delivery/Tasks/game-research-T001|T001]] has the planning handoff for the first session; once development starts, use the standard `Decisions.md`, `Plan & Status.md`, and `Sessions/` notes for resuming without chat history.
