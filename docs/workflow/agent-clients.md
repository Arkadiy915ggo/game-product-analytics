# Agent Client Compatibility

## Shared core

The repository owns one client-independent workflow:

```text
AGENTS.md
.agents/skills/
  focus-session/SKILL.md
  git-workflow/SKILL.md
game-product-analytics/30 Agents/<feature>/
```

`AGENTS.md` is the always-on entry point. Skills use the open Agent Skills format: standard YAML `name`/`description`, then Markdown instructions. Client-specific commands are convenience wrappers, not required workflow operations. The task and its four handoff layers do not contain client session identifiers needed to resume work.

Any agent capable of reading repository files can use the workflow explicitly:

> Read AGENTS.md and .agents/skills/focus-session/SKILL.md. Resume workflow-T001 from its task and saved handoff. Keep its scope and request approval before each Git/GitHub writing command.

> Use focus-session to save the current task handoff, actual checks, local changes and one next action.

> Read .agents/skills/git-workflow/SKILL.md. Inspect Git state and prepare a task-related commit proposal. Ask before any writing command.

There is no need to install an editor-specific command system, copy a private conversation, or duplicate skills. Cross-computer transport still requires an approved commit and push.

## Client discovery and invocation

| Client | Shared instructions | Shared skills | Invocation |
| --- | --- | --- | --- |
| Codex CLI / IDE | Repository `AGENTS.md` | Repository `.agents/skills/` | Natural language, `/skills`, or `$focus-session workflow-T001` / `$git-workflow status` |
| Zed Agent (native) | Repository `AGENTS.md`, subject to instruction-file precedence | Trusted worktree `.agents/skills/`, direct child folders | Natural language, skills in the `/` menu or `@skill` selector |
| Codex inside Zed | Codex's instruction loader | Codex's skill loader | Use Codex's capabilities; Zed's native skills/permissions do not govern it |
| OpenCode | Repository `AGENTS.md` | `.agents/skills/` registered in `opencode.json` | Natural language or optional `.opencode/commands/` shortcuts |
| Another file-reading agent | Explicitly read `AGENTS.md` | Explicitly read the applicable `SKILL.md` | Natural-language requests with paths |

### Codex

Launch from this repository or one of its subdirectories. Current Codex documentation specifies scanning `.agents/skills` from the working directory up to the repository root. Open `/skills` to confirm both skill names. Changes are normally detected automatically; restart if they do not appear.

Do not add another copy under `.codex/skills` or your global skill directory. A global skill with the same name can cause ambiguity; explicitly select this repository's path when necessary.

### Zed

Open and trust the repository worktree. Project-local skills load only from trusted worktrees. Open **AI > Skills**, select the project tab and check the two names. Skills must be direct children of `.agents/skills`, which this repository uses. Current native Zed skills support live reload.

Zed uses the first existing compatible project instruction file, in this order: `.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`, `AGENT.md`, `AGENTS.md`, then `CLAUDE.md`/`GEMINI.md`. A higher-priority file can shadow `AGENTS.md`. Do not create a duplicate `.rules` file just for this workflow. If another project instruction file is introduced, deliberately connect it to the canonical contract.

These settings describe Zed's native Agent. For external agents or terminal threads, follow that agent's own configuration. Using an OpenAI model inside native Zed does not turn it into Codex; the executing agent determines the loader and approval engine.

### OpenCode

`opencode.json` explicitly registers `.agents/skills`. The `.opencode/commands/` files refer to those same source files, so no OpenCode-only skill copy exists. Quit/restart OpenCode after changing its config or commands. Natural-language/manual-file invocation works without those shortcuts.

## Approval enforcement by client

The contract remains the same: approve every exact Git/GitHub write separately, forbid force/destructive operations, preserve user work and integrate through reviewed PRs. A skill does not install native permissions in another client.

- **OpenCode:** the existing `permission` rules in `opencode.json` prompt for writes and deny matching force/destructive commands. Keep normal approval mode; do not use auto-approve or session-wide **always** grants.
- **Codex:** use the client's normal approval/sandbox controls; never full-auto/yolo or bypass approvals. Project-local `.codex/rules/` only applies when its config layer is trusted. Its experimental `prefix_rule` engine handles command prefixes, not OpenCode wildcards, and outside-sandbox decisions do not by themselves guarantee a prompt for every in-sandbox write. Retain the explicit conversational checkpoint for every write. Adding native policy is a separately reviewed adapter configuration, not a silent conversion of `opencode.json`.
- **Zed native Agent:** use **AI > Tool Permissions**. A conservative starting point is terminal tool default **confirm**, with **always-deny** regex rules for force/destructive Git forms. Do not add a broad `git` allow pattern or choose **Always for terminal**. Native Zed settings do not enforce policy on external agents; configure their own permissions.
- **Other agents:** read the shared contract and configure their own tool approvals. If no native guard is available, do not claim the Markdown rule is technically enforced; require manual approval and use server-side protection.

No machine-global Codex/Zed settings are edited by this compatibility change. Review a client's effective settings before trusting approval behavior. Configure server-side `main` protection separately so the remote boundary holds regardless of which agent is used. Its setup still requires explicit approval.

## Verification

```bash
python3 scripts/check_workflow.py --core-only
```

This validates shared skills, contract paths, design/tasks/handoffs and Obsidian links without depending on an OpenCode adapter. Run without `--core-only` to include the optional OpenCode configuration/command checks.

If Codex CLI is installed, `python3 scripts/check_codex_skills.py` queries its actual app-server `skills/list` endpoint and checks the canonical paths. It requests no agent turn, model generation or Git operation. This optional probe is not a prerequisite for another client.

Verify discovery in the actual client and invoke a harmless status/planning operation before implementing. Never execute a force or destructive command merely to test that a guard blocks it. A successful Codex discovery query does not establish Zed UI behavior or command-permission enforcement.

## Laptop continuation

For the concrete repository/branch handoff and separate private-study restore, see [Laptop continuation](laptop-continuation.md). Keep private evidence outside the public product repository and authenticate on the new workstation itself.

## References

Checked on 2026-10-08:

- [Codex skills](https://developers.openai.com/codex/build-skills)
- [Codex command rules](https://developers.openai.com/codex/agent-configuration/rules)
- [Zed skills](https://zed.dev/docs/ai/skills.md)
- [Zed instructions](https://zed.dev/docs/ai/instructions.md)
- [Zed tool permissions](https://zed.dev/docs/ai/tool-permissions.md)
