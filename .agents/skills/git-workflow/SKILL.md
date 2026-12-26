---
name: git-workflow
description: Use for any Git or GitHub operation in this project, including status, branching, staging, commits, push, pull requests, review and merge. Requires separate approval for every writing command, forbids force and destructive history changes, and uses feature-tagged commits and feature branches linked to the current Kanban task.
---

# Git Workflow

## Portable invocation

Activate `git-workflow` with the client's skill loader, or read `.agents/skills/git-workflow/SKILL.md` directly. Requests such as "Inspect Git state using git-workflow" work without a client-specific command.

The behavioral approval contract is shared. Native command permissions are client-specific: consult `docs/workflow/agent-clients.md` and configure the actual executing client. An editor hosting an external agent does not necessarily control that agent's command policy. Do not assume another client's config enforces approval for you.

## Read first

Read `AGENTS.md` and the current task/handoff. Inspect repository root, `git status`, branch, remotes, diff, staged diff and recent commits before proposing changes. Read-only inspection is allowed; obey runtime permissions when they still prompt for a particular read command.

Identify the feature code and task ID from the current Kanban task. If no task exists, ask for the intended task/feature before writing. Information-only Git questions do not require inventing a task.

## Approval contract

Every command that writes local or remote Git/GitHub state requires a fresh approval **before** execution. This includes fetch (writes refs), pull, switch/checkout, branch/worktree changes, add/restore --staged, commit, push, config changes, stash, cherry-pick, revert, local merges, PR/issue/comment updates, API mutations and PR merge.

For each command, present:

1. Exact command and working directory.
2. Task, intended effect and affected paths/branch/remote.
3. Any consequence beyond that task, if applicable.

Wait for approval of that command. Run writing commands one at a time, not a chained batch hidden behind one approval. A general instruction such as "finish the task", an earlier approved commit or a previous agent's approval is not approval for a later write. Do not ask users to approve "always". Approval denied means stop that operation and preserve the work.

Follow harness permissions as well as conversational approval. Do not use aliases, scripts, another executable, API, MCP, or direct `.git` edits to bypass the same rules. Prefer long flags so `-f` is never confused with harmless short options.

## Forbidden operations

Do not execute or propose as a workaround:

- Force flags in any spelling, including `--force`, `--force-with-lease`, `--force-if-includes`, `-f`, combined `-f` forms and force-with-lease aliases.
- `git reset`, `git clean`, rebase, amend, filter-branch/filter-repo, destructive reflog expiration, prune/gc, update-ref/symbolic-ref, and direct Git metadata edits.
- Checkout/restore that discards working-tree edits, permanent stash deletion, branch deletion, and history rewriting.
- `--no-verify`, hook disabling, `gh pr merge --admin`, CI/review bypasses or attempts to relax these permissions.
- Direct commits or pushes to `main`; publishing a feature ref with `main` as its destination.

Use additive fix commits, approved ordinary merges or an approved revert to recover. If a requested recovery cannot be performed within the policy, explain and leave it for the user to perform manually. Do not reinterpret a force request as an exception.

## Branches and updates

Use lowercase kebab-case `feature/<feature>-<detail>`, e.g. `feature/review-compare-theme-matrix`. Confirm repository state before an approved switch; never auto-stash or discard existing work. Every feature has its own branch; a successor branch for another task keeps the feature code and adds a meaningful suffix.

An approved fetch can update remote refs. Update clean local `main` only with a separately approved fast-forward-only pull; if histories diverge, stop and report. Update a feature branch with an approved ordinary merge from `origin/main`, not rebase. Use `git merge --no-commit --no-ff origin/main` so changes can be reviewed before a separately approved merge commit. Report merge conflicts and resolve only understood task-related conflicts, then seek approval for the resulting commit. Never resolve unknown user changes by overwriting them.

## Commits

1. Inspect `git status`, unstaged and staged diffs, and `git log --oneline -10`. Treat pre-existing changes as user work.
2. Run checks meaningful for the task and `git diff --check`; never claim a check that did not run.
3. Select only intended files. Inspect untracked content before staging; exclude credentials, local state, generated `doc/` mirrors, plugin `data.json` and unrelated work. If unrelated files are already staged, ask how to handle them before committing.
4. Propose `git add -- <explicit-paths>` and request approval. Do not use `git add .`, `git add -A` or `git commit -a`.
5. Review the complete staged diff and `git diff --cached --check`.
6. Propose the commit and request a separate approval. Subject: `<feature> | <task-related imperative subject>`. Body: task ID, reason, important behavior changes and validation evidence. If a task explicitly requires another description, adapt its wording while retaining the feature prefix and task traceability.
7. Run hooks. If they reject the commit, investigate the failure, fix the relevant problem and obtain new stage/commit approvals; do not amend, skip hooks or silently include hook-generated changes.
8. Report the actual commit hash and residual dirty state.

Example subject: `review-compare | Compare review themes`.

## Push and pull requests

Check `gh --version` and `gh auth status`. If unauthenticated, ask the user to run `gh auth login --hostname github.com --git-protocol ssh --web`; never request a token in chat or print `gh auth token`.

Before push, verify the remote URL and destination branch. Request approval for `git push -u origin <feature-branch>`. Use a normal push only. If rejected, inspect divergence and propose an ordinary merge or stop; never force.

Before PR creation, inspect status, diff, remote tracking, every included commit (`git log origin/main..HEAD`) and the full base-to-head diff (`git diff origin/main...HEAD`). Fetching to refresh `origin/main` requires approval; otherwise explicitly identify stale local refs.

Use `.github/pull_request_template.md` to write a concrete PR body: feature, task IDs, scope, implementation summary, real checks, remaining limitations and handoff/docs paths. Request approval for an exact `gh pr create` using explicit `--repo`, `--base main`, `--head`, title and reviewed body. `--head` avoids implicit pushing/forking. Do not treat `gh pr create --dry-run` as read-only; it may still push.

Use `<feature> | <task/feature result>` for the PR title. Record and return the real PR URL. Never guess one. Mark the card Review only after actual creation and successful implementation validation.

## Merge and completion

Read PR state, base/head, reviews, mergeability and checks using `gh pr view`, `gh pr diff` and `gh pr checks`. If checks are failing, pending or review is missing, report and hold. If no CI exists, say so and rely only on actual recorded local checks plus user review; do not claim CI success.

Verify the PR targets `main` and contains only intended feature/task work. Propose the repository-supported merge method. Default to `gh pr merge <number> --merge --match-head-commit <reviewed-head-sha>` to preserve task commits and avoid merging an unreviewed new head; use squash only with user agreement. Do not use rebase merge, admin bypass or automatic branch deletion.

Request a separate merge approval. After execution, read the PR again and verify merged state and merge commit before updating Done. Update task/handoff/board on a feature or follow-up branch; publishing those final bookkeeping changes also needs approvals and a PR, not a direct commit on `main`.

Until verified merge, the current task retains focus (including closed-unmerged PRs and failed checks). Do not begin the next task automatically; task switching follows `focus-session` and requires explicit approval.

The user may configure server-side branch protection separately. A client's local command rules are not a general sandbox for arbitrary scripts or other clients. Never overstate that force protection covers every possible tool or machine.
