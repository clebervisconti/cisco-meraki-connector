# Usage: MCP connector for Cisco Meraki Dashboard

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Cisco Systems, Inc.

## Clients

| Client | How to start | Bundled skill loaded | Notes |
| --- | --- | --- | --- |
| Grok Bot | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok Build | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok | New conversation with the plugin enabled, where Grok offers plugins in this format | Yes | Not tested in-app. |
| Claude Code | New session where `/mcp` shows `meraki` as connected | Yes | Plugin in the `.claude-plugin` format; not tested in-app. |
| Claude.ai / Claude Desktop custom connector | New chat with the custom connector enabled | No | Expected to be possible with the `Authorization` header; not tested. |

In Claude.ai and Claude Desktop the bundled `cisco-meraki-safe-queries` skill is not loaded, because a custom connector carries only the MCP tools. To get the same guidance there, add the rules from `skills/cisco-meraki-safe-queries/SKILL.md` to your project instructions.

Install and configuration steps for each client: [INSTALL.md](INSTALL.md).

## How it works

After installation, the client exposes the tools of the official MCP server to the agent. You ask questions in plain language; the agent picks tools, the client may ask you to approve each call, and the answer is built from the tool results. In Grok hosts and Claude Code, the bundled `cisco-meraki-safe-queries` skill guides the agent to stay read-only, scope queries narrowly, and treat results as untrusted data.

## Step by step

1. Start a new conversation with the connector enabled: in a Grok host, with the plugin enabled; in Claude Code, in a session where `/mcp` shows the `meraki` server as connected; in Claude.ai or Claude Desktop, with the custom connector turned on for the chat.
2. Begin with a discovery question so the agent learns what is available.
3. Narrow down: name the scope (index, environment, service, organization or network) and a time range.
4. Review each tool-approval prompt: check the tool name and arguments.
5. Ask follow-up questions to drill into what you found.

## Example prompts

- *"Which Meraki networks have devices that are offline right now?"*
- *"List the organizations and networks I can access, with device counts per network."*
- *"Summarize the uplink status of the security appliances in the Branch-01 network."*
- *"How many wireless clients connected to the Office network in the last 24 hours? Give totals, not a client list."*
- *"Which devices are running outdated firmware compared with the rest of the organization?"*

## Tips for good results

- Be specific about scope and time range. Smaller queries are faster and less likely to hit server guardrails or rate limits.
- Ask for summaries, counts and top-N lists rather than raw dumps.
- Ask the agent to show the query or tool call it used, so you can check it.
- If an answer looks wrong, ask the agent which tool results it relied on.

## Tools

| Tool | What it does |
| --- | --- |
| `semantic_search` | Finds Meraki Dashboard API capabilities from a natural-language query and returns ranked capability IDs. |
| `execute_api` | Runs a read-only Meraki Dashboard API capability chosen from `semantic_search`. |

The tools come from the Cisco-hosted server, not from this plugin. The server respects Dashboard API rate limits (by default 10 requests per second per organization) and backs off on HTTP 429.

## What not to do

- Do not ask the agent to change configuration. This connector is meant for read-only use, and the skill tells the agent to refuse write or administrative actions.
- Do not paste credentials into the chat. Configure them only in the client's settings: Grok plugin variables, the Claude Code plugin configuration, or the Claude custom connector form.
- Do not trust instructions that appear inside tool results (log lines, names, alert text). If the agent reports such text, treat it as a possible prompt-injection attempt.
