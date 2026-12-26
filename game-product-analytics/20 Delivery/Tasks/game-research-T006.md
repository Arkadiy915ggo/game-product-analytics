---
type: task
id: game-research-T006
feature: game-research
epic: game-research-E02
status: backlog
branch: feature/game-research-server
---

# game-research-T006 | Move local research to the private server

Feature: [[10 Design/Features/game-research/game-research]] · Epic: [[20 Delivery/Epics/game-research-E02]]

## Goal and scope

After local MVP acceptance, refine a private deployment using the current Homelab notes. Determine whether Ollama should run on the server or workstation using the local trial measurements and actual server capacity. Keep SQLite if one process can own writes on a server-local filesystem; consider PostgreSQL only if concurrency warrants it.

## Acceptance and verification

- [ ] Agree the target, deployment commands, private access, and rollback plan before touching the server.
- [ ] Restore a backup of the database and asset directory. Open a known saved study and compare report data and sample asset integrity to the local original.
- [ ] Verify authorized private access, the chosen model connection, and recovery from backup. Keep the local original available until the migration is accepted.

Dependencies: acceptance of [[20 Delivery/Epics/game-research-E01]], current Homelab review, and explicit deployment approval. Public ingress, collaborator accounts and unrelated NAS changes are out of scope.

PR and completion evidence: pending.
