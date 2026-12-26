
## D005 — Publish shared code and keep the study evidence private

- Date: 2026-12-23
- Status: accepted
- Authority: user explicitly requested commits and pushes for laptop continuation without keys and approved extending T007 to include the paused pilot and workflow foundation. User selected a separate private repository for study evidence.
- Decision: preserve the shared product-agnostic code, design, workflow and handoff in the existing product repository. Keep raw research, source-derived notes, study inputs and report snapshots in a separate private Forgejo repository, with machine-local credentials and configuration excluded. Continue to use exact per-command Git approvals. Public `main` integration goes through reviewed PRs; the private repository uses its own reviewed history and SSH remote.
- Rationale: the laptop needs both the shared implementation and the private evidence, but the public project must not acquire private project names, links or assumptions. Splitting repositories makes that boundary explicit.
