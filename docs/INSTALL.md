# Install: MCP connector for Cisco Meraki Dashboard

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc.

This guide installs the connector in Grok Bot, Grok Build, Grok or Claude Code, or adds it to Claude.ai or Claude Desktop as a custom connector. It has not been tested inside any of these clients and is not listed in any plugin store, marketplace or connector directory; install it from this repository.

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skills | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | `.cursor-plugin/plugin.json` + `mcp.json`, where Grok offers plugins in this format | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and API key or request header | Stored by Claude with the connector | No | Unverified. Anthropic documents API-key custom connectors; Cisco currently says Claude Desktop does not yet support API-key Meraki MCP. Not tested. |

No public Grok documentation for installing plugins was verified for this release. The Grok Bot, Grok Build and Grok steps apply to any plugin host that reads the `.cursor-plugin` format; use your host's own documentation for menu names.

## 1. Check the requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support.
  - Claude.ai or Claude Desktop on a plan that allows custom connectors (see the [custom connector limits](#4e-claudeai-and-claude-desktop-custom-connector)).
- A Meraki organization on **Meraki.com**. Federal, GovCloud and localized Meraki environments are not supported by the hosted server.
- Permission to create a read-only Dashboard administrator and an API key for it.

## 2. Prepare credentials on the product side

These steps are the same for every client.

1. Create a **dedicated Meraki Dashboard administrator with read-only organization access**, limited to the organizations the agent needs. Cisco warns that an agent holding a read-write key could call the Dashboard API directly and make changes outside the MCP server.
2. Sign in to the Dashboard as that administrator and generate an API key (**Dashboard → Organization → API & Webhooks**, as Cisco documents). Consider Dashboard IP restrictions for API access if your organization uses them.

Keep the credential somewhere safe until you configure the client in step 4. Do not save it in a file inside this repository.

## 3. Add the connector to your client

The repository root is the plugin. Review the files for your client before enabling it. They are short and contain no code.

### 3A. Grok Bot

These steps apply to a host that reads the `.cursor-plugin` format (`.cursor-plugin/plugin.json` at the repository root). No public Grok Bot menu path was verified for this release. Use Grok Bot's own documentation for menu names.

**Option A: from the Git repository.** If Grok Bot can add a plugin from a Git repository URL, use `https://github.com/clebervisconti/cisco-meraki-connector` and confirm the plugin name `cisco-meraki` and version `0.1.0`.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/cisco-meraki-connector.git
```

Then point Grok Bot at the cloned folder, or copy it into Grok Bot's local plugin directory, as Grok Bot's documentation describes.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`.

### 3B. Grok Build

Same files as Grok Bot: `.cursor-plugin/plugin.json` and `mcp.json`. No public Grok Build menu path was verified for this release. Use Grok Build's own documentation for menu names.

**Option A: from the Git repository.** If Grok Build can add a plugin from a Git repository URL, use `https://github.com/clebervisconti/cisco-meraki-connector` and confirm the plugin name `cisco-meraki` and version `0.1.0`.

**Option B: from a local clone.** Clone as in [3A](#3a-grok-bot), then point Grok Build at the cloned folder as Grok Build's documentation describes.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`.

### 3C. Grok

Where Grok offers plugins in the `.cursor-plugin` format, use the same files as Grok Bot. No public Grok menu path was verified for this release. Use Grok's own documentation for menu names.

**Option A: from the Git repository.** If Grok can add a plugin from a Git repository URL, use `https://github.com/clebervisconti/cisco-meraki-connector` and confirm the plugin name `cisco-meraki` and version `0.1.0`.

**Option B: from a local clone.** Clone as in [3A](#3a-grok-bot), then point Grok at the cloned folder as Grok's documentation describes.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`.

### 3D. Claude Code

**Option A: from the Git repository.**

```text
/plugin install clebervisconti/cisco-meraki-connector
```

Claude Code documents `/plugin install` with a GitHub `owner/repo` address (recent versions). If yours does not support it, use Option B. The [Claude Code plugin install guide](https://code.claude.com/docs/en/plugins/install) describes the current install commands, including marketplaces.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/cisco-meraki-connector.git
claude --plugin-dir ./cisco-meraki-connector
```

Optional check: `claude plugin validate ./cisco-meraki-connector`.

Before enabling the plugin, review `.claude-plugin/plugin.json` and `.mcp.json`.

### 3E. Claude.ai and Claude Desktop (custom connector)

Claude.ai and Claude Desktop do not install this repository. You add the MCP endpoint as a custom connector by URL in Claude's connector settings, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp), which also lists the plans that allow custom connectors. Then enter the values in [4E](#4e-claudeai-and-claude-desktop-custom-connector). Read the Cisco and Anthropic notes there first.

## 4. Configure

### 4A. Grok Bot variables

Open the plugin settings in Grok Bot and enter:

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `MERAKI_DASHBOARD_API_KEY` | Yes | Yes | API key of a dedicated Dashboard administrator with **read-only** organization access. Sent as a bearer token. |

Grok Bot stores the value and substitutes it into the `${VAR}` placeholder in `mcp.json` at connection time. No public Grok Bot settings path was verified for this release.

### 4B. Grok Build variables

Open the plugin settings in Grok Build and enter the same variable as [4A](#4a-grok-bot-variables): `MERAKI_DASHBOARD_API_KEY`. Grok Build stores the value and substitutes it into `mcp.json`. No public Grok Build settings path was verified for this release.

### 4C. Grok variables

Where Grok offers plugins in this format, open the plugin settings and enter the same variable as [4A](#4a-grok-bot-variables): `MERAKI_DASHBOARD_API_KEY`. No public Grok settings path was verified for this release.

### 4D. Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for this `userConfig` option when you enable the plugin. It is marked sensitive, so it is masked when you type it and is stored in Claude Code's credential store. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `meraki_dashboard_api_key` | Yes | Yes | `MERAKI_DASHBOARD_API_KEY` | Meraki Dashboard API key of a read-only administrator. |

Claude Code substitutes it into the `${user_config.KEY}` placeholder in `.mcp.json`:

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

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`. To change the key later, use the `/plugin` command to manage the plugin and its configuration, then restart Claude Code.

### 4E. Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skills. Instead, you add the MCP endpoint yourself as a **custom connector by URL**.

Anthropic's custom connector help documents an API-key sign-in method, including sending the key as `Authorization: Bearer`. Cisco's Meraki MCP pages currently say that Claude Desktop custom connectors support unauthenticated and OAuth servers, and that an API-key-authenticated Meraki MCP connection is not yet supported in Claude Desktop. This project has not tested either client. Treat this route as unverified.

| Field | Value |
| --- | --- |
| URL | `https://mcp.meraki.com/mcp` |
| Credential | Read-only Dashboard API key, sent as Anthropic documents for API-key custom connectors. |

Use the same dedicated read-only API key as for the other clients. If the connector cannot be added or cannot authenticate, use Claude Code or a Grok host instead.

### Scope

The hosted server supports **Meraki.com only**. Federal, GovCloud and localized Meraki environments need the [open-source self-hosted server](https://github.com/CiscoDevNet/cisco-meraki-mcp-official), which this plugin deliberately does not package (it would add local code and dependencies).

## 5. Verify

1. Reload the connector:
   - Grok Bot: reload the plugin or restart Grok Bot.
   - Grok Build: reload the plugin or restart Grok Build.
   - Grok: reload the plugin or restart Grok, where plugins in this format are offered.
   - Claude Code: restart Claude Code, then run `/mcp` and check that the `meraki` server is connected.
   - Claude.ai / Claude Desktop: start a new chat and enable the custom connector for it, if the connector could be added.
2. Check that the client lists the tools from the `meraki` server (see [Tools exposed](../README.md#tools-exposed)). Expect `semantic_search` and `execute_api`.
3. Ask a harmless read-only question, for example: *"Which Meraki networks have devices that are offline right now?"*
4. If the client shows a tool-approval prompt, check the tool name and arguments before approving. Approve `execute_api` only for read (GET) operations.

If something fails, see [Troubleshooting](#troubleshooting) below and [README troubleshooting](../README.md#troubleshooting).

## Troubleshooting

### Grok Bot

- **No tools appear:** confirm `MERAKI_DASHBOARD_API_KEY` is filled in. An empty variable may skip the server or send the literal `${MERAKI_DASHBOARD_API_KEY}` text. Reload or restart after editing.
- **`${user_config...}` text or a duplicate server:** Grok Bot should read `mcp.json`, not `.mcp.json`. If that happens, report it in a GitHub issue.
- Menu names were not verified. Use Grok Bot's documentation.

### Grok Build

- Same checks as Grok Bot: `MERAKI_DASHBOARD_API_KEY`, reload or restart, and `mcp.json` rather than `.mcp.json`.
- Menu names were not verified. Use Grok Build's documentation.

### Grok

- Where Grok offers plugins in this format, use the same checks as Grok Bot.
- Menu names were not verified. Use Grok's documentation.

### Claude Code

- **`meraki` missing or failed in `/mcp`:** run `/plugin`, open this plugin's configuration, and confirm `meraki_dashboard_api_key` is set. Keep `"type": "http"` in `.mcp.json`. Restart Claude Code after changing options.
- **Manifest errors:** in a local clone, run `claude plugin validate ./cisco-meraki-connector`.
- **Install from Git fails:** your Claude Code version may not support `/plugin install owner/repo`. Use `claude --plugin-dir` with a local clone.

### Claude.ai and Claude Desktop

- **Cannot add or authenticate the connector:** Cisco currently documents that Claude Desktop does not yet support API-key Meraki MCP. Anthropic documents API-key custom connectors. This route is unverified. Use Claude Code or a Grok host if it fails.
- **Skills missing:** custom connectors do not load `skills/`. Paste the rules from the skill files into project instructions if you need the same guidance.

### All clients

- **HTTP 401:** the API key is wrong, revoked, or lacks organization access. Create a new read-only key and update it in the client. Never paste the key into chat.
- **HTTP 429:** narrow the question to one organization or network.
- **Organization not found:** the hosted server supports Meraki.com only.

## Update

- **Grok Bot, Grok Build and Grok:** pull the latest version (or update it in the host).
- **Claude Code:** update the plugin with the `/plugin` command, or `git pull` in a local clone.
- **Claude.ai / Claude Desktop:** nothing to update in the connector, but re-check its tools.

Review [CHANGELOG.md](../CHANGELOG.md) after every update. Re-check the tool list after vendor upgrades, because tools come from the vendor server at runtime.

## Uninstall

1. Remove or disable the connector in each client: the plugin in Grok Bot, Grok Build or Grok, the plugin in Claude Code (`/plugin`), or the custom connector in Claude's connector settings.
2. Revoke or delete the credential you created for it on the product side.
