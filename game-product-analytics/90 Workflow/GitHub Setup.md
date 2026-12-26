# GitHub Setup

## Installed on this computer

Official GitHub CLI 2.102.0 is installed in `~/.local/bin/gh`. The downloaded Linux amd64 asset was SHA-256 checked against the official GitHub release metadata. Other computers need their own installation from [GitHub CLI](https://cli.github.com/).

If `gh` is not found, add `~/.local/bin` to your terminal PATH or use its full path. Authenticate yourself; never paste credentials into notes or an agent chat:

```bash
gh auth login --hostname github.com --git-protocol ssh --web
gh auth status
```

Existing Git SSH access and GitHub CLI authentication are separate. The repository remote is `Arkadiy915ggo/game-product-analytics`.

## Agent activation

Use the shared `AGENTS.md` and `.agents/skills/` in your chosen client. See [[90 Workflow/Agent Clients]] for Codex, Zed and direct file-reading invocation. Natural-language focus, handoff and Git requests work without an OpenCode command.

### Optional OpenCode shortcuts

Quit and restart OpenCode after changing config, commands or skills. Normal approval mode is required: do not enable `--auto`, auto-approve mode or approve Git writes with **always** if you want a prompt for each operation. Do not add permissive per-agent Git rules that override the project policy.

Commands after restart:

- `/focus-session workflow-T001` — start/resume one task using its saved context.
- `/handoff` — save portable status and session outputs; publishing requires separate approvals.
- `/git-workflow status` — inspect safely.
- `/git-workflow commit` — propose a task-tagged commit and request approval.
- `/git-workflow pr` — review the full branch and request push/PR approvals separately.

## PR flow

The agent loads `git-workflow`, inspects state, and proposes exact commands. Approve each write separately. Examples are instructions, not pre-approved commands:

```bash
git switch -c feature/review-compare-theme-matrix
git add -- <explicit-task-files>
git commit -m 'review-compare | Compare review themes' -m 'Task: review-compare-T001'
git push -u origin feature/review-compare-theme-matrix
gh pr create --repo Arkadiy915ggo/game-product-analytics --base main --head feature/review-compare-theme-matrix --title 'review-compare | Compare review themes' --body-file <reviewed-pr-body>
```

After review and required checks, request a new approval for merge. Default to a merge commit to preserve task-tagged commits; use another repository-supported method only after approval. Never use `--admin`. Confirm the actual merged state before updating the task to Done. A missing CI suite is not evidence that tests passed.

## Recommended server-side protection

Propose a GitHub ruleset for `main`: require PRs, block force pushes and branch deletion, and require relevant CI checks once they exist. Do not require another reviewer's approval unless a reviewer is actually available for this solo project. Protection availability depends on repository visibility and GitHub plan. These remote settings are not applied by a local agent's configuration and need separate approval.

## Limits of local command permissions

The configured rules gate shell commands in OpenCode and deny obvious force/destructive forms. They are not an OS sandbox for arbitrary scripts, aliases, external MCP tools or other coding clients. AGENTS.md supplies the same behavioral contract to other agents; their own tool permissions must enforce approvals too. Server-side protection enforces the remote branch boundary independently.
