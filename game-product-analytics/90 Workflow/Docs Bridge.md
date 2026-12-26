# Docs Bridge Setup

## Source and mirror

The vault is `game-product-analytics/` inside the repository. The existing Project Docs Bridge plugin supports this layout:

- Source root: `..` (repository root, relative to the vault).
- Mirror root: `doc` (relative to the vault).
- Vault subtree: automatically excluded by the plugin to prevent recursion.
- Keep default hidden-folder and dependency exclusions; also add `reports/**` if generated analysis reports should stay out of the documentation view.

Example:

```text
src/game_product_analytics/<feature>/docs/implementation.md
    → game-product-analytics/doc/src/game_product_analytics/<feature>/docs/implementation.md
```

For the workflow tooling foundation, source documentation is `docs/workflow/implementation.md`; its mirror is `doc/docs/workflow/implementation.md`.

## Install locally

The user maintains the plugin in a separate repository named `plugin-obsidian-tasks`. On this computer it is at `/home/arkadiy915/Repos/Personal/plugin-obsidian-tasks`; choose its local checkout on another computer rather than copying that absolute path into shared state.

1. Build with `npm run build:docs` in the plugin repository after installing its dependencies.
2. Install only `plugins/project-docs-bridge/main.js` and `manifest.json` into this vault's `.obsidian/plugins/project-docs-bridge/`.
3. Enable **Project Docs Bridge** in Obsidian Community plugins.
4. Review source/mirror settings, validate configuration, then run **Initialize mirror**.
5. Configure attachments as **Same folder as current file** or a folder within `doc/`.

Do not copy plugin `data.json` from another computer. It contains local settings, baselines and conflict state. This task prepares integration; it does not install or initialize the plugin.

## Ownership and synchronization

Git tracks original design, backlog and agent notes in this vault, and original implementation docs outside it. Unlike the plugin's generic local-vault recommendation, do not ignore this entire vault: its source notes are shared project data.

Git ignores `doc/`, local `.obsidian/` state (except the portable template-folder setting) and `.project-docs-trash/`. Each computer installs plugins and initializes its own mirror. Exclude `doc/` and plugin state from Obsidian Sync when Git is the collaboration transport.

Edit source documentation directly, or through the plugin's managed mirror after initialization. Conflicts require explicit resolution; neither agents nor users should edit generated mirror files as a second independent source. The plugin skips filesystem symlinks, including the root compatibility link to PRODUCT_DIRECTION; the real research note is already in the vault.
