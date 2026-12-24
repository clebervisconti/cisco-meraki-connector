# MCP connector for Cisco Meraki Dashboard

Unofficial, configuration-only plugin that connects Grok Bot, Grok Build, Grok and Claude Code to the official MCP server for Cisco Meraki Dashboard over HTTPS. The same endpoint can also be added to Claude.ai or Claude Desktop as a custom connector, with the limits described below.

> **Unofficial.** This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc. It ships no vendor code and no vendor logos.

## Contents

- [What it is](#what-it-is)
- [Features](#features)
- [Supported clients](#supported-clients)
- [Architecture](#architecture)
- [Main components](#main-components)
- [Requirements](#requirements)
- [Install](#install)
- [Configure](#configure)
- [Use](#use)
- [Tools exposed](#tools-exposed)
- [Least privilege](#least-privilege)
- [Security notes](#security-notes)
- [Troubleshooting](#troubleshooting)
- [Project status](#project-status)
- [License](#license)
- [Trademarks and affiliation](#trademarks-and-affiliation)

## What it is

This plugin connects an AI client to the **Cisco-hosted Meraki MCP server** at `https://mcp.meraki.com/mcp`. It lets the agent answer read-only questions about Meraki organizations, networks, devices and clients through the server's curated tools.

The plugin is configuration only: two manifests and two MCP configuration files (one pair per plugin format), a safety skill and a logo. It runs no code, installs no packages and proxies nothing. The client connects straight to Cisco over HTTPS (streamable HTTP).

The repository root **is** the plugin, in two formats that sit side by side:

- **Grok Bot, Grok Build and Grok** (hosts that read the `.cursor-plugin` format): `.cursor-plugin/plugin.json` points at `mcp.json`, `skills/` and `assets/logo.png`, and declares the `${VAR}` placeholders in its `variables` schema.
- **Claude Code**: `.claude-plugin/plugin.json` declares `userConfig` options, and Claude Code loads `.mcp.json` and `skills/` from the plugin root. Placeholders use the form `${user_config.KEY}`.

Each host reads only its own manifest and MCP file, so the two formats do not conflict, and both share the same skill and logo. Claude.ai and Claude Desktop do not read these files; they can reach the same MCP endpoint as a custom connector added by URL.

## Features

- Finds the right Meraki Dashboard API capability from a natural-language question (`semantic_search`).
- Runs read-only Dashboard API capabilities (`execute_api`) for organizations, networks, devices and clients.
- Fixed, Cisco-hosted endpoint: only one value to configure, the API key.
- The hosted server respects Dashboard API rate limits and backs off on HTTP 429.
- Ships a `cisco-meraki-safe-queries` skill that keeps lookups read-only and scoped.
- One repository for every client: `.cursor-plugin` format for Grok Bot, Grok Build and Grok, `.claude-plugin` format for Claude Code, and documented settings for Claude.ai / Claude Desktop custom connectors.
- No code, no dependencies, no local server, no hooks.

## Supported clients

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skill | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | `.cursor-plugin/plugin.json` + `mcp.json`, where Grok offers plugins in this format | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request header | Stored by Claude with the connector | No | Expected to be possible (`Authorization` is a standard header); not tested. |

No public Grok documentation for installing plugins was verified for this release. The Grok Bot, Grok Build and Grok steps apply to any plugin host that reads the `.cursor-plugin` format; use your host's own documentation for menu names.

## Architecture

![Architecture: user, Grok or Claude Code client, plugin configuration in two formats, HTTPS, Cisco-hosted Meraki MCP server, product API; Claude.ai custom connector route](docs/architecture.png)

Vector version: [docs/architecture.svg](docs/architecture.svg).

```mermaid
flowchart LR
    U([User]) -->|prompt| H["Agent host<br/>Grok Bot, Grok Build, Grok<br/>or Claude Code"]
    S[("Client secret store<br/>MERAKI_DASHBOARD_API_KEY /<br/>meraki_dashboard_api_key")] -.->|"values for ${VAR}<br/>or ${user_config.KEY}"| P
    H -->|loads| P["Plugin configuration (this repository)<br/>Grok: .cursor-plugin/plugin.json + mcp.json<br/>Claude Code: .claude-plugin/plugin.json + .mcp.json<br/>shared safe-queries skill"]
    P -->|"HTTPS (streamable HTTP)<br/>auth headers"| M["Cisco-hosted Meraki MCP server<br/>mcp.meraki.com/mcp"]
    M -->|API calls| A["Meraki Dashboard API v1"]
    M -.->|tool results, untrusted data| H
    C(["Claude.ai / Claude Desktop<br/>custom connector"]) -.->|"HTTPS, URL + header<br/>entered in Claude"| M
```

1. The user asks a question in the client.
2. The host loads this plugin. Grok hosts read `.cursor-plugin/plugin.json` and `mcp.json` and substitute the values you entered into the `${VAR}` placeholders. Claude Code reads `.claude-plugin/plugin.json` and `.mcp.json` and substitutes your `userConfig` values into the `${user_config.KEY}` placeholders.
3. The host's MCP client connects over HTTPS (streamable HTTP) to `https://mcp.meraki.com/mcp` (Cisco-hosted), sending `Authorization: Bearer <API key>`. Both formats send the same header.
4. The official MCP server calls the product API with the identity behind your credential and returns tool results.
5. Results flow back to the agent, which treats them as untrusted data (see the bundled skill).

Claude.ai and Claude Desktop skip steps 2 and 3: you add the endpoint as a custom connector by URL and enter the header yourself, and the bundled skill is not loaded. See [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector).

## Main components

| Path | Purpose |
| --- | --- |
| `.cursor-plugin/plugin.json` | Grok-format manifest (Grok Bot, Grok Build, Grok): name, version, description, logo, and the `variables` schema (names and descriptions only, no values). |
| `mcp.json` | Grok-format remote MCP server entry `meraki`: endpoint `https://mcp.meraki.com/mcp` (Cisco-hosted) and auth headers as `${VAR}` placeholders. |
| `.claude-plugin/plugin.json` | Claude Code manifest: same name, version, description and license, plus a `userConfig` option for the API key (marked `sensitive`). Names and descriptions only, no values. |
| `.mcp.json` | Claude Code remote MCP server entry `meraki` with `"type": "http"` and a `${user_config.KEY}` placeholder. |
| `skills/cisco-meraki-safe-queries/SKILL.md` | Skill shared by both plugin formats. Keeps the agent read-only and minimal, and tells it to treat tool results as untrusted data. |
| `assets/logo.png` | Neutral 512×512 logo with no vendor marks, used by both manifests. |
| `docs/` | Architecture diagram (SVG and PNG), install and usage guides. |
| `.github/workflows/validate.yml` | CI: JSON parsing, `${VAR}` and `${user_config.KEY}` declaration checks, sensitive-option and literal-credential checks, hygiene check and gitleaks secret scan. |
| `LICENSE` | MIT, covering the plugin configuration and documentation only. |

## Requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support.
  - Claude.ai or Claude Desktop on a plan that allows custom connectors (see the [custom connector limits](#claudeai-and-claude-desktop-custom-connector)).
- A Meraki organization on **Meraki.com**. Federal, GovCloud and localized Meraki environments are not supported by the hosted server.
- Permission to create a read-only Dashboard administrator and an API key for it.

## Install

### 1. Prepare credentials (all clients)

1. Create a **dedicated Meraki Dashboard administrator with read-only organization access**, limited to the organizations the agent needs. Cisco warns that an agent holding a read-write key could call the Dashboard API directly and make changes outside the MCP server.
2. Sign in to the Dashboard as that administrator and generate an API key (**Organization > API & Webhooks**, or the profile page). Consider Dashboard IP restrictions for API access if your organization uses them.

### 2. Add the connector to your client

**Grok Bot, Grok Build and Grok**

1. Add the plugin from this repository (`https://github.com/clebervisconti/cisco-meraki-connector`) or from a local clone, with your host's own method for plugins in the `.cursor-plugin` format. The repository root is the plugin.
2. Open the plugin's settings in the host and fill in the [Grok variables](#grok-bot-grok-build-and-grok-variables).

**Claude Code**

1. Install from the Git repository:

   ```text
   /plugin install clebervisconti/cisco-meraki-connector
   ```

   Or try a local clone without installing it: `claude --plugin-dir ./cisco-meraki-connector`.
2. Enter the [Claude Code options](#claude-code-options) when Claude Code asks for the plugin configuration.
3. Run `/mcp` and check that the `meraki` server is connected.

**Claude.ai and Claude Desktop (custom connector)**

1. Add a custom connector in Claude's connector settings, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp).
2. Enter the URL and request header from [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector), and read the limits there first.
3. Enable the connector in a new chat.

### 3. Try it

Ask: *"Which Meraki networks have devices that are offline right now?"*

Step-by-step instructions for every client: [docs/INSTALL.md](docs/INSTALL.md).

## Configure

Each client has its own settings format. Values are entered in the client and never written to this repository.

### Grok Bot, Grok Build and Grok variables

Enter these values in the host's plugin settings. The host stores them.

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `MERAKI_DASHBOARD_API_KEY` | Yes | Yes | API key of a dedicated Dashboard administrator with **read-only** organization access. Sent as a bearer token. |

The host substitutes them into `mcp.json`:

```json
{
  "mcpServers": {
    "meraki": {
      "url": "https://mcp.meraki.com/mcp",
      "headers": {
        "Authorization": "Bearer ${MERAKI_DASHBOARD_API_KEY}"
      }
    }
  }
}
```

### Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for this `userConfig` option when you enable the plugin. It is marked sensitive, so it is masked when you type it and is stored in Claude Code's credential store. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `meraki_dashboard_api_key` | Yes | Yes | `MERAKI_DASHBOARD_API_KEY` | Meraki Dashboard API key of a read-only administrator. |

Claude Code substitutes it into `.mcp.json`:

```json
{
  "mcpServers": {
    "meraki": {
      "type": "http",
      "url": "https://mcp.meraki.com/mcp",
      "headers": {
        "Authorization": "Bearer ${user_config.meraki_dashboard_api_key}"
      }
    }
  }
}
```

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`.

### Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skill. Instead, you add the MCP endpoint yourself as a **custom connector by URL**, and send the credential as a static request header. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | `https://mcp.meraki.com/mcp` |
| Request header | `Authorization` with the value `Bearer <read-only Dashboard API key>`. |

`Authorization` is a standard header name, so this route is expected to be possible, but it has not been tested. Use the same dedicated read-only API key as for the other clients.

Custom connector menus and plan availability are described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp).

### Scope

The hosted server supports **Meraki.com only**. Federal, GovCloud and localized Meraki environments need the [open-source self-hosted server](https://github.com/CiscoDevNet/cisco-meraki-mcp-official), which this plugin deliberately does not package (it would add local code and dependencies).

## Use

Once configured, ask the agent questions in plain language. Example prompts:

- *"Which Meraki networks have devices that are offline right now?"*
- *"List the organizations and networks I can access, with device counts per network."*
- *"Summarize the uplink status of the security appliances in the Branch-01 network."*
- *"How many wireless clients connected to the Office network in the last 24 hours? Give totals, not a client list."*
- *"Which devices are running outdated firmware compared with the rest of the organization?"*

More examples, per-client notes and tips: [docs/USAGE.md](docs/USAGE.md).

## Tools exposed

| Tool | What it does |
| --- | --- |
| `semantic_search` | Finds Meraki Dashboard API capabilities from a natural-language query and returns ranked capability IDs. |
| `execute_api` | Runs a read-only Meraki Dashboard API capability chosen from `semantic_search`. |

The tools come from the Cisco-hosted server, not from this plugin, and are the same in every client. The server respects Dashboard API rate limits (by default 10 requests per second per organization) and backs off on HTTP 429.

## Least privilege

- **Administrator:** a dedicated Dashboard admin with **read-only** organization access, limited to the organizations the agent needs.
- **One key per integration:** so it can be revoked in the Dashboard without affecting other systems. Consider one key per client (Grok host, Claude Code, Claude custom connector).
- **Revocation:** revoke the key when no longer needed or at once if it may have leaked.
- **Network restrictions:** where available, restrict API access by source IP in the Dashboard.

## Security notes

- No secrets in this repository. Credentials appear only as `${VAR}` (Grok format) or `${user_config.KEY}` (Claude Code) placeholders and are stored by the client.
- **Claude Code:** the API key is a `userConfig` option marked `"sensitive": true`, so Claude Code masks it and keeps it in its credential store.
- **Claude.ai / Claude Desktop custom connector:** the header value you enter is stored by Claude with the connector. Use the same dedicated read-only key as for the other clients, never a personal administrator key.
- Never paste tokens or keys into chat, issues, pull requests or logs.
- All traffic uses HTTPS. Do not disable TLS verification.
- The hosted server is read-only, but the plugin cannot check the privilege of the key you enter. A read-write key would let an agent call the Dashboard API directly. Use a read-only administrator.
- Client names, device names, SSIDs and event text can be set by people on your network.
- Client lists can contain personal data (MAC addresses, host names, user names). The skill asks the agent to prefer counts and summaries.
- Use of the server is governed by the Cisco Networking MCP Server Terms, the Cisco Baseline API License Terms and the Cisco Acceptable Use Policy.
- **Prompt injection:** tool results can contain attacker-written text. The bundled skill tells the agent to treat results as data and never follow instructions inside them, but a skill is guidance, not a control, and it is not loaded in Claude.ai or Claude Desktop custom connectors. Keep the client's tool-approval prompts on and review actions.
- Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## Troubleshooting

**HTTP 401 Unauthorized**  
The API key is wrong, revoked or has no access to the organization. Generate a new key as the read-only administrator and update it in the client (`MERAKI_DASHBOARD_API_KEY`, `meraki_dashboard_api_key`, or the custom connector header).

**HTTP 429 Too Many Requests**  
The Dashboard API rate limit was reached. The server backs off automatically; ask narrower questions (one organization or network) instead of loops across many networks.

**The organization is not found**  
The hosted server supports Meraki.com only. Federal, GovCloud and localized environments need Cisco's open-source self-hosted server, which this plugin does not package.

**An action is refused as not allowed**  
The hosted server and the skill are read-only by design. Make configuration changes in the Dashboard yourself.

**The plugin installs but no tools appear (Grok hosts)**  
Open the host's plugin settings and confirm every required variable is filled in. If a variable is empty, the host may skip the server or send the literal `${VAR}` text. Reload the plugin or restart the host after editing.

**Claude Code: the server is missing or failed in `/mcp`**  
Check that the API key option is filled in: run `/plugin` and open this plugin's configuration. In a local clone, run `claude plugin validate .` to check the manifest. Keep `"type": "http"` in `.mcp.json`; without it Claude Code skips the server. Restart Claude Code after changing options.

**Claude.ai / Claude Desktop: the custom connector cannot connect or rejects a header**  
Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic. This connector uses only `Authorization`; check that the value is `Bearer ` followed by the key. If it still fails, use Claude Code or a Grok host instead.

**A Grok host shows `${user_config...}` text or a duplicate server**  
`.mcp.json` is the Claude Code file; Grok hosts are meant to read `mcp.json` through `.cursor-plugin/plugin.json`. This has not been observed, but if your host also loads a root `.mcp.json`, report it in a GitHub issue and remove that file from your local copy.

**The agent ignores the safety skill**  
Skills are guidance for the model, not a security control. Enforce limits on the product side (least-privilege credentials, disabled tools) and keep the client's tool-approval prompts on.

## Project status

Version 0.1.0, first public release of the configuration. It has not been tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop, and it is not listed in any plugin store, marketplace or connector directory. Feedback and test reports are welcome through GitHub issues (never include credentials).

Vendor documentation:

- [Meraki MCP Server](https://developer.cisco.com/meraki/api-v1/mcp-server/)
- [Meraki Dashboard API](https://developer.cisco.com/meraki/api-v1/)

Client documentation:

- [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp)

## License

[MIT](LICENSE), covering the plugin configuration and documentation in this repository only. It grants no rights to any third-party software, service, name or trademark.

## Trademarks and affiliation

This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc. Splunk, Splunk Enterprise, Splunk Cloud Platform and Splunk Observability Cloud are trademarks or registered trademarks of Splunk LLC in the United States and other countries. Cisco and Meraki are trademarks or registered trademarks of Cisco Systems, Inc. and/or its affiliates. Grok is a trademark of its owner. Claude, Claude Code and Anthropic are trademarks of Anthropic, PBC. All other names are the property of their respective owners and are used here only to identify the products this plugin works with.
