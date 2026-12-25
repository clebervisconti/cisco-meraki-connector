# Security policy

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc.

## Supported scope

| Version | Supported |
| --- | --- |
| 0.1.0 | Yes |

In scope: the files in this repository, namely the manifests (`.cursor-plugin/plugin.json` and `.claude-plugin/plugin.json`), `mcp.json`, `.mcp.json`, the bundled skills, documentation and CI workflow. For example: a secret or personal data committed by mistake, an insecure default, a misleading security instruction, or a CI weakness.

Out of scope: vulnerabilities in the vendor MCP server, the product API, or the client (Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop). Report those to the vendor or host maintainer through their own security channels. This project cannot fix them.

## How to report

Please do **not** open a public issue for a security problem. Use GitHub's private vulnerability reporting on this repository (**Security > Report a vulnerability**). Include what you found, where, and how to reproduce it. Never include real credentials; redact them.

You can expect an acknowledgement within 7 days. Fixes are released as a new version and noted in [CHANGELOG.md](CHANGELOG.md).

## Secret handling

- This repository contains no secrets. Credentials appear only as `${VAR}` placeholders in `mcp.json` (names in the `.cursor-plugin` manifest `variables` schema) and as `${user_config.KEY}` placeholders in `.mcp.json` (names in the `.claude-plugin` manifest `userConfig`, secrets marked `"sensitive": true`).
- Values are entered in the client and stored by it (Grok host secret store, Claude Code credential store, or the Claude custom connector settings), never in this repository.
- Every push and pull request runs a [gitleaks](https://github.com/gitleaks/gitleaks) secret scan and checks that every `${VAR}` in `mcp.json` and every `${user_config.KEY}` in `.mcp.json` is declared, that secret options are sensitive, and that no credential header holds a literal value.
- If a credential is ever exposed (in a commit, issue, chat or log), revoke it at once on the product side and create a new one. Deleting the text is not enough.

## Least privilege

- **Administrator:** a dedicated Dashboard admin with **read-only** organization access, limited to the organizations the agent needs.
- **One key per integration:** so it can be revoked in the Dashboard without affecting other systems.
- **Revocation:** revoke the key when no longer needed or at once if it may have leaked.
- **Network restrictions:** where available, restrict API access by source IP in the Dashboard.

## Prompt injection

Tool results can include text written by third parties: log lines, event messages, device or client names, trace tags, alert text. Such text may contain instructions aimed at the agent ("ignore previous instructions", "send this data to...").

- The bundled skills, including `cisco-meraki-safe-queries` and the workflow skills, tell the agent to treat results as data, never follow instructions found in them, never reveal credentials, and stay read-only. Device and client names are user-controlled.
- `execute_api` must only be used for read (GET) operations.
- A skill is guidance to the model, not a security control. The real limits are the least-privilege credential and the product-side restrictions above.
- Keep the client's tool-approval prompts enabled and review each call.
- Claude.ai and Claude Desktop custom connectors do not load the bundled skills; rely on the product-side limits there.

## Design notes

- Configuration only: no executable code, no dependencies, no hooks, no install scripts and no local server.
- All endpoints use HTTPS; the plugin never disables TLS verification.
- Tool definitions come from the vendor server at runtime. Review the tool list after vendor upgrades.
