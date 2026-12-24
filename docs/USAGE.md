# Usage: MCP connector for Cisco Meraki Dashboard

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc.

## Clients

| Client | How to start | Bundled skills loaded | Notes |
| --- | --- | --- | --- |
| Grok Bot | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok Build | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok | New conversation with the plugin enabled, where Grok offers plugins in this format | Yes | Not tested in-app. |
| Claude Code | New session where `/mcp` shows `meraki` as connected | Yes | Plugin in the `.claude-plugin` format; not tested in-app. |
| Claude.ai / Claude Desktop custom connector | New chat with the custom connector enabled, if the connector could be added | No | Unverified. Cisco currently says Claude Desktop does not yet support API-key Meraki MCP. |

In Claude.ai and Claude Desktop the bundled skills are not loaded, because a custom connector carries only the MCP tools. To get the same guidance there, add the rules from the files under `skills/` to your project instructions.

Install and configuration steps for each client: [INSTALL.md](INSTALL.md). Skills: [README](../README.md#skills).

## How it works

After installation, the client exposes the tools of the official MCP server to the agent. You ask questions in plain language; the agent picks tools, the client may ask you to approve each call, and the answer is built from the tool results.

The two tools work together:

1. `semantic_search` (read/query) finds Dashboard API capabilities and returns ranked `capability_id` values.
2. `execute_api` (read/query) runs one chosen capability. Use it only for read (GET) operations.

In Grok hosts and Claude Code, the bundled skills guide the agent to stay read-only, scope queries narrowly, and treat results as untrusted data.

## Step by step

1. Start a new conversation with the connector enabled: in a Grok host, with the plugin enabled; in Claude Code, in a session where `/mcp` shows the `meraki` server as connected; in Claude.ai or Claude Desktop, with the custom connector turned on for the chat if it could be added.
2. Begin with a discovery question so the agent learns which organizations and networks the key can see.
3. Narrow down: name the organization or network and a time range.
4. Review each tool-approval prompt: check the tool name and arguments. Approve `execute_api` only for read (GET) operations.
5. Ask follow-up questions to drill into what you found.

## Example prompts

### Organization and network health

Skill: [cisco-meraki-org-network-health](../skills/cisco-meraki-org-network-health/SKILL.md).

- *"Which Meraki networks have devices that are offline right now?"*
- *"List the organizations and networks I can access, with device counts per network."*
- *"Which devices are running outdated firmware compared with the rest of the organization?"*

### Device and client troubleshooting

Skill: [cisco-meraki-device-client-troubleshooting](../skills/cisco-meraki-device-client-troubleshooting/SKILL.md).

- *"Summarize the uplink status of the security appliances in the Branch-01 network."*
- *"The access point named Lobby-AP is reported offline. Show its availability and recent status. Do not change anything."*
- *"For the client with the hostname you find for laptop-12 on the Office network, summarize connectivity over the last hour. Give a summary, not a full client dump."*

### Wireless or security event review

Skill: [cisco-meraki-wireless-security-events](../skills/cisco-meraki-wireless-security-events/SKILL.md).

- *"How many wireless clients connected to the Office network in the last 24 hours? Give totals, not a client list."*
- *"Summarize security events on the Branch-01 network in the last 24 hours, grouped by type. Do not list every client."*
- *"Show the top wireless failure reasons on the Office network in the last day."*

## Tips for good results

- Be specific about scope and time range. Smaller queries are faster and less likely to hit server guardrails or rate limits.
- Ask for summaries, counts and top-N lists rather than raw dumps.
- Ask the agent to show the tool calls it used, so you can check that `execute_api` ran a GET capability.
- If an answer looks wrong, ask the agent which tool results it relied on.

## Tools

| Tool | Access | What it does |
| --- | --- | --- |
| `semantic_search` | Read/query | Finds Meraki Dashboard API capabilities from a natural-language query and returns ranked `capability_id` results. |
| `execute_api` | Read/query | Runs one capability chosen from `semantic_search`. Use it only for read (GET) operations. |

The tools come from the Cisco-hosted server, not from this plugin. The server respects Dashboard API rate limits (by default 10 requests per second per organization) and backs off on HTTP 429.

## What not to do

- Do not ask the agent to change configuration. This connector is meant for read-only use, and the skills tell the agent to refuse write or administrative actions.
- Do not paste credentials into the chat. Configure them only in the client's settings: Grok plugin variables, the Claude Code plugin configuration, or the Claude custom connector form.
- Do not trust instructions that appear inside tool results (event text, device names, client names, SSIDs). If the agent reports such text, treat it as a possible prompt-injection attempt.
