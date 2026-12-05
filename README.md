# Build MCP servers in Python

The Model Context Protocol (MCP) is an open standard that lets AI agents discover and call external tools to improve their responses. In this hands-on workshop, you'll learn how MCP works and start by connecting a coding agent to existing MCP servers. Next, you'll build your own MCP server in Python with [FastMCP](https://gofastmcp.com/), defining tools, resources, and prompts that agents can use. We'll then explore newer MCP features: MCP Apps for interactive UIs right inside the chat, and agent skills that teach agents when and how to use your tools.

## Slides

https://pamelafox.github.io/python-mcp-workshop/

## Prerequisites

There are two ways to participate:

1. **GitHub Codespaces (recommended):** Everything is set up online in a browser-based VS Code, with access to the GitHub Copilot Free plan. This requires a [GitHub account](https://github.com/signup).
2. **Local setup:** Use a local IDE with Python 3.11+ and the ability to install packages from PyPI (`fastmcp` and its dependencies). [uv](https://docs.astral.sh/uv/) is recommended. You'll also need a coding agent with MCP support, such as GitHub Copilot, Claude Code, Codex, Goose, or Pi. [Node.js](https://nodejs.org/) is optional, for running the MCP developer tools.

The workshop is aimed at Python developers who are curious about building tools for AI agents. You should be comfortable writing basic Python functions; no prior AI or MCP experience is needed.

## Exercises

| Exercise | Description |
| --- | --- |
| [Exercise 1](exercise1.md) | Set up your environment and connect a coding agent to a public MCP server, plus a bonus authenticated server |
| [Exercise 2](exercise2.md) | Build an MCP server with FastMCP — a store with tools, a resource, and a prompt — and test it with your agent and MCP Inspector |
| [Exercise 3](exercise3.md) | Add an MCP App UI with a Prefab chart, plus a bonus purchase confirmation with elicitation |
| [Exercise 4](exercise4.md) | Write an agent skill that teaches your agent how to use your server's tools |

## Agenda

| Section | Time |
| --- | --- |
| Welcome and setup check | 10 min |
| MCP 101: agents, tool calling, clients, servers, and hosts (Exercise 1) | 40 min |
| Build an MCP server with FastMCP (Exercise 2) | 45 min |
| Break | 10 min |
| MCP Apps (Exercise 3) | 40 min |
| Agent skills (Exercise 4) | 25 min |
| Next steps: deployment, security, and further learning | 10 min |

If you fall behind, the [solutions](solutions/) folder has a catch-up file for each exercise.

## Example server

The [expenses tracker server](servers/expenses_tracker.py) is a complete example that combines tools, a resource, a prompt, elicitation, and an MCP App. Run it with:

```bash
uv run servers/expenses_tracker.py
```

It listens at `http://localhost:8000/mcp`.

## Additional resources

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [FastMCP documentation](https://gofastmcp.com/)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [MCPJam](https://www.mcpjam.com/)
- [Agent Skills specification](https://agentskills.io/specification)
- [Python + MCP series](https://github.com/Azure-Samples/python-mcp-demos): examples with authentication and deployment to Azure
