# Template Guide

Core Templates uses this folder (`.obsidian/templates.json`). Insert a template into a newly named note using Obsidian's **Templates: Insert template** command. Only `{{date}}` and `{{time}}` are core substitutions; replace angle-bracket placeholders manually or ask the agent to fill them.

| Template | Destination |
| --- | --- |
| [[40 Templates/Feature]] | `10 Design/Features/<feature>/<feature>.md` |
| [[40 Templates/Epic]] | `20 Delivery/Epics/<feature>-E01.md` |
| [[40 Templates/Task]] | `20 Delivery/Tasks/<feature>-T001.md` |
| [[40 Templates/Decisions]] | `30 Agents/<feature>/Decisions.md` |
| [[40 Templates/Plan and Status]] | `30 Agents/<feature>/Plan & Status.md` |
| [[40 Templates/Session]] | `30 Agents/<feature>/Sessions/YYYY-MM-DD-NN.md` |
| [[40 Templates/Scratch]] | `30 Agents/<feature>/Scratch.md` |

Create the first three during design/refinement. Create the agent workspace only when a feature starts development. Add a linked task card to the board; keep task status and board column synchronized. Run `python3 scripts/check_workflow.py --core-only` from the repository root after editing shared workflow state.

Card format: `- [ ] [feature-code] feature-code-T001 | [[20 Delivery/Tasks/feature-code-T001|Task title]] #feature/feature-code`. Keep the feature/task prefix outside the link alias so extra pipe characters cannot confuse the Kanban renderer.

Use the local Python 3 or virtual-environment executable. Run the checker without `--core-only` to also validate the optional OpenCode adapter.

For implementation documentation, use the conventions in `docs/workflow/implementation.md`; document the real feature alongside its owning code rather than creating another copy in the vault.
