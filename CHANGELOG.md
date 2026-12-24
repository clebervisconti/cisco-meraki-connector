# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-24

### Added

- Plugin manifest `.cursor-plugin/plugin.json` for `cisco-meraki` with a `variables` schema (`MERAKI_DASHBOARD_API_KEY`).
- `mcp.json` remote MCP server entry for `https://mcp.meraki.com/mcp` (Cisco-hosted) with credentials as `${VAR}` placeholders.
- `cisco-meraki-safe-queries` skill for read-only, bounded use and prompt-injection awareness.
- Neutral logo with no vendor marks.
- README, install and usage guides, architecture diagram (SVG, PNG and Mermaid), security policy.
- GitHub Actions workflow: JSON validation, `${VAR}` declaration check, hygiene check and gitleaks secret scan.
- Claude Code support: `.claude-plugin/plugin.json` (same name, version, author, license and unofficial description as the Grok manifest) with the `userConfig` option `meraki_dashboard_api_key` (marked `"sensitive": true`), and `.mcp.json` with `"type": "http"` and a `${user_config.KEY}` placeholder. Both plugin formats coexist at the repository root and share `skills/` and the logo.
- Client matrix and separate install and configuration steps for Grok Bot, Grok Build, Grok, Claude Code and Claude.ai / Claude Desktop custom connectors, including the header limits of custom connectors.
- Architecture diagram shows both plugin formats and the custom connector route.
- Validator checks for the Claude manifest and `.mcp.json`: JSON parsing, documented `userConfig` keys, every `${user_config.KEY}` declared and used, secrets marked sensitive with no default, no literal credentials, same name and version as the Grok manifest.

### Notes

- Unofficial; not affiliated with or endorsed by Cisco Systems, Inc.
- Not yet tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop, and not listed in any plugin store, marketplace or connector directory.
