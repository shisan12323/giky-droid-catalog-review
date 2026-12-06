# Giky API Catalog Review for Factory Droid

Compare two saved pricing snapshots from [Giky API](https://gikyapi.com/) before committing an image or video budget. The plugin registers a local MCP server with two tools. `inspect_catalog_model` shows prices and their conditions for a model. `compare_catalog_model` shows added, removed, and changed rate rows across two saved files.

### Setup

1. Install Factory Droid and Node.js 20 or later. Download the [Giky Catalog Review v0.1.0 MCPB prerelease](https://github.com/shisan12323/giky-api-desktop-catalog-review/releases/tag/v0.1.0). Verify its SHA-256 `08036225d1f0f95648fcd6479ca9a2b5ff6ba179f2685071ba55e6954b8f07a2`, then unzip it into a directory you control.
2. In the shell that starts Droid, set `GIKY_REVIEW_ENTRY` to the absolute path of the extracted `server/index.mjs`. Set `GIKY_REVIEW_CURRENT` and `GIKY_REVIEW_PREVIOUS` to the absolute paths of the JSON snapshots. For a quick check, use the synthetic files from the release's source repository. The synthetic `synthetic-product-demo` slug compares 0.25 and 0.28 USD per second under matching conditions.
3. Add this publisher's Git marketplace with `droid plugin marketplace add shisan12323/giky-droid-catalog-review`. Then install `droid plugin install catalog-review@giky-droid-catalog-review --scope user`. Check it with `droid plugin list --scope user` and `droid mcp list`.

The server reads the two files you select and does not make external requests. It needs no Giky API key. A file over 2 MiB, an unknown model, or snapshots with different currencies cause a tool error. Saved prices may be out of date. See the [Giky API developer documentation](https://gikyapi.com/docs/) for the current catalog. Generating actual media is a separate paid operation.
