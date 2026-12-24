# Review of the repository as left on main

This review covers `main` at commit `5e908e4` (`feat: initial unofficial connector plugin for Grok and Claude Code`), before the Grok Build changes in this pull request. The goal is continuity: keep both plugin formats working, fix clear defects, and avoid restyling parts that already work.

Review method: read every tracked file; parse the four JSON manifests; run `.github/scripts/validate.py`; compare docs with Cisco's Meraki MCP pages, Claude Code plugin docs, and Anthropic's custom connector help; scan for secrets and personal data. No in-app test of Grok Bot, Grok Build, Grok, Claude Code, Claude.ai, or Claude Desktop was run.

## Summary

The baseline is a coherent configuration-only plugin. Both manifests are valid JSON, share name `cisco-meraki` and version `0.1.0`, declare every placeholder, mark the Claude API key sensitive, and contain no literal credentials. CI runs the local validator and a gitleaks scan. The architecture diagram matches the documented data flow.

The main gaps were documentation quality and missing workflow skills, not broken plugin wiring. Clear defects on `main` were leftover trademark text for products this plugin does not connect to, leftover usage wording from another template, SECURITY.md mentioning an `examples/` directory that does not exist, a thin tool table, and a Claude Desktop claim that was more optimistic than Cisco's current Meraki MCP page.

## Manifests and MCP configs

Checked files: `.cursor-plugin/plugin.json`, `mcp.json`, `.claude-plugin/plugin.json`, `.mcp.json`.

| Check | Result on main |
| --- | --- |
| Valid JSON | Pass. All four files parse. |
| Consistent names and versions | Pass. Both manifests use `name` `cisco-meraki` and `version` `0.1.0`. Author name is `clebervisconti`. License is MIT. |
| Every placeholder declared | Pass. `mcp.json` uses `${MERAKI_DASHBOARD_API_KEY}`, declared and required in the Grok `variables` schema. `.mcp.json` uses `${user_config.meraki_dashboard_api_key}`, declared in Claude `userConfig`. |
| Secrets marked sensitive in Claude `userConfig` | Pass. `meraki_dashboard_api_key` has `"sensitive": true`, `"required": true`, and no default. |
| No literal credentials | Pass. The Authorization header is `Bearer` plus a placeholder in both MCP files. |
| Placeholder styles not mixed | Pass. Grok file uses `${VAR}` only. Claude file uses `${user_config.KEY}` only. |
| Claude remote server type | Pass. `.mcp.json` sets `"type": "http"`. |
| Endpoint | Pass. Both MCP files use `https://mcp.meraki.com/mcp`. |

These files were left unchanged in this pull request. They already met the checks above.

Notes that are not defects:

- The Claude manifest does not set `mcpServers` or `skills`. Claude Code loads `.mcp.json` and `skills/` from the plugin root by default. That matches Claude Code's documented layout.
- The Grok `mcp.json` entry has no `"type"` field. The Grok-format examples in this family of plugins omit it. Claude Code needs `"type": "http"` in `.mcp.json`, which is present.
- Cisco's own Claude Code snippet uses `${MERAKI_DASHBOARD_API_KEY}` in `.mcp.json`. This plugin correctly uses `${user_config.meraki_dashboard_api_key}` because it is a Claude Code plugin with `userConfig`, not a project-level MCP file.

## Documentation

### Accuracy and consistency

Working and consistent on `main`:

- Unofficial / not endorsed language is present in README, INSTALL, USAGE, and SECURITY.
- Endpoint, bearer header, Meraki.com-only hosted scope, rate-limit backoff, and read-only key warning match Cisco's Meraki MCP pages.
- Dual-format explanation (`.cursor-plugin` + `mcp.json` versus `.claude-plugin` + `.mcp.json`) is consistent across README, INSTALL, and the architecture diagram.
- Install docs already avoided inventing Grok menu names and said that no public Grok plugin-install documentation was verified.
- Claude Code commands `/plugin install owner/repo`, `claude --plugin-dir`, `claude plugin validate`, `/plugin`, and `/mcp` match current Claude Code docs.
- Project status correctly says the plugin was not tested in-app and is not listed in a plugin store.

### Findings on main

**High**

1. README trademarks section listed trademarks for products this plugin does not connect to. That is leftover copy, not a Meraki fact. **Fixed** in this pull request.

**Medium**

2. Tool reference was a two-row table with no read/query label, no GET-only rule on `execute_api`, and no description of how `semantic_search` and `execute_api` work together. Cisco documents exactly those two tools. **Fixed.**
3. Only one skill existed (`cisco-meraki-safe-queries`). Comparable connector plugins in this series also shipped only a safety skill on `main`; this task asked for workflow skills. **Fixed** by adding three workflow skills and linking all skills from the README.
4. `docs/USAGE.md` step 3 said to name the scope as "index, environment, service, organization or network". Index, environment, and service are leftover template wording. **Fixed.**
5. Claude.ai / Claude Desktop docs said the custom connector route was "expected to be possible" because `Authorization` is a standard header. Anthropic's current custom connector help documents API-key sign-in, including `Authorization: Bearer`. Cisco's Meraki MCP pages currently say Claude Desktop custom connectors support unauthenticated and OAuth servers, and that API-key Meraki MCP is not yet supported in Claude Desktop. The old wording hid that conflict. **Fixed** by stating both sources and leaving the route unverified.
6. SECURITY.md listed `examples` as in-scope files. This repository has no `examples/` directory. **Fixed.**

**Low**

7. Install and configure sections grouped Grok Bot, Grok Build, and Grok. The task asked to keep or improve separate sections. **Fixed** with separate install, configure, and troubleshooting notes. Menu names remain unverified and are labeled as such.
8. Dashboard API key path was written as `Organization > API & Webhooks, or the profile page`. Cisco documents `Dashboard → Organization → API & Webhooks`. The profile-page alternative was not verified. **Fixed** by using Cisco's documented path only.
9. Troubleshooting was partly grouped under "Grok hosts". **Fixed** with per-client notes.
10. README and USAGE example prompts were not grouped by workflow. **Fixed.**
11. Architecture diagram and README Mermaid text said "safe-queries skill" / "shared safe-queries skill". Accurate for one skill; stale after workflow skills. **Fixed.** `docs/architecture.svg` was updated and `docs/architecture.png` was re-rendered.

**Unverified claims that remain labeled as unverified**

- In-app behavior on every listed client.
- Grok Bot, Grok Build, and Grok plugin menu paths.
- Whether Claude.ai or Claude Desktop can add `https://mcp.meraki.com/mcp` with an API key today.
- Live `tools/list` argument names such as `top_k`. Skills mention `top_k` only "when that argument exists".
- Exact capability IDs. Skills tell the agent to discover IDs with `semantic_search` rather than hard-coding them.

No invented Grok menu names were found on `main`. Claude custom-connector menu names in Anthropic's help article were not copied into the install steps; the docs pointed at that article instead. That remains the safer choice.

## Validator and CI

`.github/scripts/validate.py` on `main` did what its docstring claimed:

- JSON parse of every `*.json` file.
- Grok `${VAR}` declared and used.
- Claude name/version match, documented `userConfig` keys, `${user_config.KEY}` declared and used, sensitive secrets with no default, `"type": "http"` on remote Claude servers.
- No literal credentials in credential headers; bearer-token and API-key-shaped literals scanned.
- Manifest logo / mcp / skills paths exist.
- Every `SKILL.md` found by recursive glob had frontmatter with `name` and `description`.
- Hygiene: publisher placeholder, home paths, iCloud paths, email addresses.

Gaps on `main`:

- The skill check was a recursive `SKILL.md` glob, not an explicit `skills/*/SKILL.md` walk. A skill directory without `SKILL.md` would not fail. **Fixed:** the validator now requires `skills/` and checks every `skills/*/SKILL.md` for `name` and `description`, and still checks any other `SKILL.md`.
- The validator does not check README links, changelog version, or live MCP tool schemas. That is acceptable for a configuration-only repo; those stay documentation duties.
- Hygiene does not look for organization IDs or private host names beyond the listed patterns. Manual review of `main` found none.

`.github/workflows/validate.yml` on `main`:

- `permissions: contents: read` is appropriate.
- `actions/checkout@v4.2.2` is pinned to a release tag, not a commit SHA. Tag pins can move if a tag is rewritten. **Remains.** Changing the pin was not required to fix a current failure, and SHA pinning is a follow-up hardening choice.
- gitleaks runs from `ghcr.io/gitleaks/gitleaks:v8.30.1` against the working tree and git history, with `--redact`.
- The workflow does not claim to run `claude plugin validate` or a live MCP connection.

Local run of the baseline validator passed before any edits.

## Architecture diagram

On `main`, `docs/architecture.svg` and `docs/architecture.png` matched the README:

- User → agent host (Grok Bot, Grok Build, Grok, or Claude Code) → plugin configuration in two formats → HTTPS to `mcp.meraki.com/mcp` → Meraki Dashboard API v1.
- Claude.ai / Claude Desktop shown as a custom connector by URL, with plugin files and skills unused.
- Auth header `Authorization: Bearer <API key>`.
- Grok `${VAR}` and Claude `${user_config.KEY}` placeholders.
- Tool results return as untrusted data.

The only stale label after this work was the single "safe-queries skill" box. That label was updated, and the PNG was re-rendered.

## Security and public-repo hygiene

On `main`:

- No API keys, bearer tokens, or private keys in the tree.
- No personal email addresses in tracked files. The initial commit uses the publisher's GitHub noreply address.
- No local usernames, macOS or Linux home-directory paths, iCloud paths, homelab host names, or organization IDs.
- Publisher name `clebervisconti` appears as intended.
- `.gitignore` excludes `.env`, keys, and local JSON overrides.
- SECURITY.md describes private vulnerability reporting and least privilege.

The GitHub and Origin copies of this repository are private. This pull request does not change visibility.

## Other open-source practice notes

These are below a typical public-repo checklist, but they are not defects in the plugin wiring:

- No `CONTRIBUTING.md`, issue templates, or pull request template. **Remains.** Not required for this change.
- GitHub Actions checkout is tag-pinned, not SHA-pinned. **Remains.**
- The repository has a single commit on `main`. History is short and clean.
- LICENSE is MIT with a note that it covers only this plugin configuration and documentation. That is appropriate.

## What this pull request fixed

- Removed unrelated trademark sentences from the README.
- Expanded the tool reference and GET-only `execute_api` rule.
- Added three workflow skills; kept and lightly tightened the safety skill; linked every skill from the README.
- Split Grok Bot, Grok Build, and Grok install, configure, and troubleshooting notes, without inventing menu names.
- Grouped example prompts by workflow.
- Corrected USAGE leftover scope wording, SECURITY.md `examples` mention, and the Dashboard API key path.
- Recorded the Cisco versus Anthropic Claude Desktop conflict and left that route unverified.
- Extended the validator to check every `skills/*/SKILL.md`.
- Updated CHANGELOG `0.1.0` and re-rendered the architecture PNG after the SVG label change.
- Added this review file.

## What remains

- No in-app verification on Grok Bot, Grok Build, Grok, Claude Code, Claude.ai, or Claude Desktop.
- Grok plugin menu paths are still undocumented here because no public source was verified.
- Claude.ai / Claude Desktop custom connector support for this API-key MCP server is still unverified, and Cisco's current Claude Desktop note is negative.
- Live MCP tool schemas and capability IDs were not fetched from `https://mcp.meraki.com/mcp` (that needs a real API key).
- Actions remain pinned to `actions/checkout@v4.2.2` rather than a commit SHA.
- No CONTRIBUTING guide or issue templates.
- Repository visibility is unchanged (private on GitHub and Origin).
