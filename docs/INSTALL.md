# Install: MCP connector for Cisco Meraki Dashboard

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc.

This guide installs the connector in Grok Bot, Grok Build, Grok or Claude Code, or adds it to Claude.ai or Claude Desktop as a custom connector. It has not been tested inside any of these clients and is not listed in any plugin store, marketplace or connector directory; install it from this repository.

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skill | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | `.cursor-plugin/plugin.json` + `mcp.json`, where Grok offers plugins in this format | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request header | Stored by Claude with the connector | No | Expected to be possible (`Authorization` is a standard header); not tested. |

No public Grok documentation for installing plugins was verified for this release. The Grok Bot, Grok Build and Grok steps apply to any plugin host that reads the `.cursor-plugin` format; use your host's own documentation for menu names.

## 1. Check the requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support.
  - Claude.ai or Claude Desktop on a plan that allows custom connectors (see the [custom connector limits](#4c-claudeai-and-claude-desktop-custom-connector)).
- A Meraki organization on **Meraki.com**. Federal, GovCloud and localized Meraki environments are not supported by the hosted server.
- Permission to create a read-only Dashboard administrator and an API key for it.

## 2. Prepare credentials on the product side

These steps are the same for every client.

1. Create a **dedicated Meraki Dashboard administrator with read-only organization access**, limited to the organizations the agent needs. Cisco warns that an agent holding a read-write key could call the Dashboard API directly and make changes outside the MCP server.
2. Sign in to the Dashboard as that administrator and generate an API key (**Organization > API & Webhooks**, or the profile page). Consider Dashboard IP restrictions for API access if your organization uses them.

Keep the credential somewhere safe until you configure the client in step 4. Do not save it in a file inside this repository.

## 3. Add the connector to your client

### 3A. Grok Bot, Grok Build and Grok

These steps apply to any plugin host that reads the `.cursor-plugin` format. The repository root is the plugin (`.cursor-plugin/plugin.json` at the root). Use whichever method your host supports, with the menu names from your host's documentation.

**Option A: from the Git repository.** If your host can add a plugin from a Git repository URL, use `https://github.com/clebervisconti/cisco-meraki-connector` and confirm the plugin name `cisco-meraki` and version `0.1.0`.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/cisco-meraki-connector.git
```

Then point the host at the cloned folder, or copy it into the host's local plugin directory, as your host's documentation describes.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`. They are short and contain no code.

### 3B. Claude Code

**Option A: from the Git repository.**

```text
/plugin install clebervisconti/cisco-meraki-connector
```

Installing straight from a Git address needs a recent Claude Code version. If yours does not support it, use Option B. The [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference) describes the current install commands, including marketplaces.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/cisco-meraki-connector.git
claude --plugin-dir ./cisco-meraki-connector
```

Optional check: `claude plugin validate ./cisco-meraki-connector`.

Before enabling the plugin, review `.claude-plugin/plugin.json` and `.mcp.json`. They are short and contain no code.

### 3C. Claude.ai and Claude Desktop (custom connector)

Claude.ai and Claude Desktop do not install this repository. You add the MCP endpoint as a custom connector by URL in Claude's connector settings, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp), which also lists the plans that allow custom connectors. Then enter the values in [4C](#4c-claudeai-and-claude-desktop-custom-connector).

## 4. Configure

### 4A. Grok Bot, Grok Build and Grok variables

Open the plugin settings in the host and enter:

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `MERAKI_DASHBOARD_API_KEY` | Yes | Yes | API key of a dedicated Dashboard administrator with **read-only** organization access. Sent as a bearer token. |

The host stores the values and substitutes them into the `${VAR}` placeholders in `mcp.json` at connection time.

### 4B. Claude Code options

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

### 4C. Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skill. Instead, you add the MCP endpoint yourself as a **custom connector by URL**, and send the credential as a static request header. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | `https://mcp.meraki.com/mcp` |
| Request header | `Authorization` with the value `Bearer <read-only Dashboard API key>`. |

`Authorization` is a standard header name, so this route is expected to be possible, but it has not been tested. Use the same dedicated read-only API key as for the other clients.

### Scope

The hosted server supports **Meraki.com only**. Federal, GovCloud and localized Meraki environments need the [open-source self-hosted server](https://github.com/CiscoDevNet/cisco-meraki-mcp-official), which this plugin deliberately does not package (it would add local code and dependencies).

## 5. Verify

1. Reload the connector:
   - Grok hosts: reload the plugin or restart the host.
   - Claude Code: restart Claude Code, then run `/mcp` and check that the `meraki` server is connected.
   - Claude.ai / Claude Desktop: start a new chat and enable the custom connector for it.
2. Check that the client lists the tools from the `meraki` server (see [Tools exposed](../README.md#tools-exposed)).
3. Ask a harmless read-only question, for example: *"Which Meraki networks have devices that are offline right now?"*
4. If the client shows a tool-approval prompt, check the tool name and arguments before approving.

If something fails, see [Troubleshooting](../README.md#troubleshooting).

## Update

- **Grok hosts:** pull the latest version (or update it in the host).
- **Claude Code:** update the plugin with the `/plugin` command, or `git pull` in a local clone.
- **Claude.ai / Claude Desktop:** nothing to update in the connector, but re-check its tools.

Review [CHANGELOG.md](../CHANGELOG.md) after every update. Re-check the tool list after vendor upgrades, because tools come from the vendor server at runtime.

## Uninstall

1. Remove or disable the connector in each client: the plugin in a Grok host, the plugin in Claude Code (`/plugin`), or the custom connector in Claude's connector settings.
2. Revoke or delete the credential you created for it on the product side.
