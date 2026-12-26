# Continue from another computer

The shared product repository contains implementation, workflow, design and portable agent handoffs. Private study evidence belongs in a separate private repository and is never required to read the product code or run neutral fixtures.

## 1. Obtain the shared code

Clone `Arkadiy915ggo/game-product-analytics` using the GitHub SSH access already configured on the other computer. Do not copy tokens into a URL or ask an agent for an SSH key. If GitHub CLI is needed, follow `game-product-analytics/90 Workflow/GitHub Setup.md`; use a browser/device authorization flow on the laptop itself.

Use `main` once both publication PRs have merged. Until then, `feature/game-research-mvp` holds the integrated pilot, and `feature/game-research-publication` holds the combined pilot, workflow and handoff once pushed. Inspect the remote refs and PR states before choosing a branch. On an existing clone, updating refs requires a separate Git approval under the repository's workflow.

## 2. Recover task context

Read in this order:

1. `AGENTS.md`;
2. `game-product-analytics/20 Delivery/Backlog.md`;
3. the linked active task;
4. `game-product-analytics/30 Agents/game-research/Plan & Status.md`, `Decisions.md` and its latest session;
5. `.agents/skills/focus-session/SKILL.md` and `.agents/skills/git-workflow/SKILL.md`.

For the paused pilot implementation, inspect `feature/game-research-mvp`, then read `src/game_product_analytics/PILOT.md`. Do not infer private app IDs, source labels or study questions from test fixtures. Study inputs and generated outputs stay outside this public repository.

## 3. Install runtime dependencies

Use a project-local virtual environment or `uv`, not the system Python:

```bash
uv venv
uv pip install --python .venv/bin/python -e .
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
```

If `uv` is not installed, create and activate `.venv` using the README's standard Python commands. Do not create an API key merely to run offline fixtures or the report. Ollama is needed only for a new local assessment; no remote model is needed for a saved report.

## 4. Obtain private research separately

Clone the private study from the SSH clone URL shown by the authorized private Git service or supplied by the repository owner. Configure access locally on the workstation.

```bash
git clone "$PRIVATE_STUDY_SSH_URL" Steam-Study-T007
```

Set `PRIVATE_STUDY_SSH_URL` locally before running the command. The private repository's `README.md` lists what is stored, the excluded source materials and local validation. Open `report.html` directly from disk; its images are embedded. `next-run.md` and `next-run.json` are the prepared follow-up instructions and inputs. Viewing the report needs no product environment or model access.

Some re-indexing utilities still depend on original machine-specific source paths. These are documented restoration requirements, not completed portable rebuilds. Review `sources/README.md` before attempting to regenerate the source-derived frames. No API call is needed for the current offline report.

## 5. Safety and scope on the laptop

- Never copy `.env`, API keys, SSH private keys, local plugin state or provider session logs into a commit.
- Do not send the private study directory to an external model wholesale. Supply only the public observations needed for a specific prompt.
- T007 retains focus through its actual PR merge; T001 and `workflow-T001` remain paused. Publishing checkpoints does not by itself complete any card.
- New provider usage needs an explicit decision and a configured spending cap. The optional study budget is not automatic permission to spend.
- Each Git write, including fetch, branch switch, staging, commit, push and merge, needs fresh approval under this repository's contract.
