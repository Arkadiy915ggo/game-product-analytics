# Agent Clients

The shared workflow lives in repository `AGENTS.md`, `.agents/skills/` and this vault. OpenCode, Codex and Zed use the same source skills and handoff notes; no editor-specific slash command is required.

## Start or resume in any client

> Read AGENTS.md and .agents/skills/focus-session/SKILL.md. Resume workflow-T001 from the task and Plan & Status. Keep one active task and ask before every Git/GitHub write.

For a handoff, ask to save the current task's handoff using `focus-session`. For Git, ask to inspect or prepare the requested operation using `git-workflow`.

## Native shortcuts

- Codex: `/skills` or `$focus-session workflow-T001`.
- Zed native Agent: trust the repository, then find skills in **AI > Skills**, the `/` menu or `@skill` selector.
- OpenCode: optional `/focus-session`, `/git-workflow` and `/handoff` command wrappers after restart.

If the client has no skill loader, read the `SKILL.md` file directly. Its instructions do not depend on a particular tool API.

## Important distinction

The contract is shared; technical permissions belong to the executing client. `opencode.json` does not control Codex or Zed. Codex inside Zed follows Codex's own loader/permissions, not Zed's native Agent settings.

Implementation and setup details: `docs/workflow/agent-clients.md` outside the vault. Once Docs Bridge is initialized, open the generated `doc/docs/workflow/agent-clients.md` mirror. It is not a separate source of truth.
