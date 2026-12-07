# Exercise 4: Write an agent skill for your server

Your MCP server gives the agent new *capabilities*: tools it can call. An [agent skill](https://agentskills.io/) gives the agent *know-how*: instructions for when and how to use those capabilities to complete a task. In this exercise, you'll write a skill that teaches your agent how to plan a shopping order for an event using your store server from [Exercise 2](exercise2.md) and [Exercise 3](exercise3.md).

- [Step 1: Learn where skills live](#step-1-learn-where-skills-live)
- [Step 2: Create the skill](#step-2-create-the-skill)
- [Step 3: Try out the skill](#step-3-try-out-the-skill)
- [Step 4: Add a reference file](#step-4-add-a-reference-file)
- [Step 5: Customize the skill for your store](#step-5-customize-the-skill-for-your-store)
- [Step 6: Serve the skill from your MCP server](#step-6-serve-the-skill-from-your-mcp-server)
- [Take it further](#take-it-further)

Before you start, make sure that your store server is running over HTTP and that your agent is connected to it:

```bash
uv run servers/store_server.py
```

> 🏃 **Catching up?** If you didn't finish Exercise 3, start from the solution, then start the server:
>
> ```bash
> mkdir -p servers
> cp solutions/exercise3/store_server.py servers/store_server.py
> ```

---

## Step 1: Learn where skills live

A skill is a folder containing a `SKILL.md` file, plus any optional supporting files:

```text
event-shopping-planner/
├── SKILL.md          # Required: metadata and instructions
└── references/       # Optional: extra docs, loaded only when needed
    └── quantity-guide.md
```

`SKILL.md` starts with YAML frontmatter containing a `name` (which must match the folder name) and a `description`. Agents load **only** the name and description of every skill at startup. When a task matches a skill's description, the agent reads the rest of `SKILL.md`, and it reads supporting files only if the instructions point to them. This *progressive disclosure* means that you can install many skills without filling up the agent's context.

Project skills live in a folder of your repository. The folder depends on your agent:

| Agent | Project skills folder |
| --- | --- |
| GitHub Copilot in VS Code | `.agents/skills/`, `.github/skills/`, or `.claude/skills/` |
| Claude Code (Desktop or CLI) | `.claude/skills/` |

The steps below use `.agents/skills/` for GitHub Copilot and `.claude/skills/` for Claude Code.

---

## Step 2: Create the skill

Create a `SKILL.md` file in the skills folder for your agent:

- **GitHub Copilot**: `.agents/skills/event-shopping-planner/SKILL.md`
- **Claude Code**: `.claude/skills/event-shopping-planner/SKILL.md`

Add this content to the file:

```markdown
---
name: event-shopping-planner
description: Plan and buy products from the product-store MCP server for an event, such as a party, brunch, or team meeting, for a given number of guests and budget. Use when the user asks what to buy for an event or wants to shop for a group.
---

# Event shopping planner

Plan a shopping order for an event using the product-store MCP server tools.

## Workflow

1. **Gather the details.** Find the type of event, the number of guests, and the budget in the user's request. If the number of guests or the budget is missing, ask the user before calling any tools.
2. **Check the inventory.** Call the `list_products` tool. Never guess product names, prices, or stock levels.
3. **Plan the quantities.** Choose products that suit the event, and a quantity of each that serves every guest.
4. **Fit the budget and stock.** Make sure that the total cost is within the budget and that no quantity exceeds the available stock. If the plan doesn't fit, reduce quantities or swap products, and explain the trade-off.
5. **Present the plan.** Show a table with the columns Product, Quantity, Unit price, and Subtotal, followed by the total cost and the remaining budget.
6. **Buy only after approval.** Ask the user to approve the plan. Only after they approve, call `buy_product` once for each product in the plan. If a purchase fails, report the error, and ask the user before changing the plan.
7. **Wrap up.** Summarize what was purchased and the total spent. If the `show_inventory_chart` tool is available, call it to show the remaining stock.

## Rules

- Use only the product-store MCP tools for inventory and purchases. Don't read or edit the server's source code to answer questions about the store.
- Never call `buy_product` before the user approves the plan.
```

Notice how the skill is written:

- The **description** says both *what* the skill does and *when* to use it, using words that a user is likely to say. That's what the agent matches against.
- The **workflow** refers to your MCP tools by name, and describes the order in which to call them.
- The **rules** add guardrails that tool schemas alone can't express, like asking for approval before buying.

---

## Step 3: Try out the skill

Start a **new** chat or session so that your agent discovers the new skill.

1. Check that your agent found the skill:

   - **GitHub Copilot in VS Code**: Type `/` in the chat, and look for `event-shopping-planner` in the list.
   - **Claude Code Desktop**: Type `/` in the prompt box and look for `event-shopping-planner`.

2. Test whether the agent picks the skill on its own, based on its description:

   ```text
   I'm hosting 12 people for brunch on Saturday, and I can spend $60. What should I get from the store?
   ```

   You should see the agent read `SKILL.md` early on, then call `list_products`, and then present a plan as a table. It should **not** buy anything yet.

3. Approve the plan, and watch the agent call `buy_product` for each product. Since you added elicitation in Exercise 3, you'll also confirm each purchase in a form. Both layers are useful: the skill makes the agent ask about the overall plan, and elicitation makes the *server* ask about each purchase, even when no skill is loaded.

4. Test what happens when details are missing:

   ```text
   Help me shop for a party
   ```

   The agent should ask for the number of guests and the budget before calling any tools.

5. You can also invoke the skill explicitly, which is helpful when the agent doesn't pick it on its own:

   ```text
   /event-shopping-planner 8 people, team meeting, $40 budget
   ```

---

## Step 4: Add a reference file

Skills can bundle supporting files that the agent loads only when it needs them. Add a quantity guide that helps the agent decide how much to buy.

1. Create a `references/quantity-guide.md` file inside your skill folder:

   - **GitHub Copilot**: `.agents/skills/event-shopping-planner/references/quantity-guide.md`
   - **Claude Code**: `.claude/skills/event-shopping-planner/references/quantity-guide.md`

   Add this content to the file:

   ```markdown
   # Quantity guide

   Plan quantities per guest, rounding up:

   | Event | Items per guest |
   | --- | --- |
   | Brunch | 2 food items |
   | Party | 3 food items |
   | Team meeting | 1 food item |

   - Add 10% extra for events with more than 10 guests.
   - Offer a variety: no single product should be more than half of the total quantity.
   ```

   Adjust the guide to fit your store's theme. A bookshop might plan books per reader, and a plant shop might plan plants per room.

2. In `SKILL.md`, update the **Plan the quantities** step so that it points at the new file:

   ```markdown
   3. **Plan the quantities.** Read [the quantity guide](references/quantity-guide.md), then choose products that suit the event, and a quantity of each that follows the guide.
   ```

3. Start a new chat or session, and send the brunch prompt from Step 3 again. Check that the agent reads the quantity guide, and that the new plan follows it.

---

## Step 5: Customize the skill for your store

Now make the skill your own. Pick one or more of these changes, then test the skill again in a new chat:

- **Fit your theme.** Rewrite the description and workflow for your store. A bookshop could have a `book-club-planner` skill, and a coffee roaster could have an `office-coffee-planner` skill.
- **Ask the agent to write a skill.** Agents are good at writing skills! Try a prompt like:

  ```text
  Create a project skill named restock-advisor that uses the product-store MCP tools to find products that are low in stock and recommends how many of each to reorder. It must not buy anything.
  ```

  Inspect the generated `SKILL.md`. Check that the folder name matches the `name` field, that the description says when to use the skill, and that the body describes a repeatable workflow rather than one fixed answer.

> 💡 **Tip:** If the agent doesn't use your skill when you expect it to, the description is usually the problem. Add the words and phrases that users actually say, and keep the description specific enough that it doesn't match unrelated tasks.

## Step 6: Serve the skill from your MCP server

So far, your skill is a standalone folder, so only people with a copy of this repository get it. A skill can also be served by the MCP server itself, using the MCP [skills extension](https://modelcontextprotocol.io/seps/2640-skills-extension). Then everyone who connects to your server gets the skill, and they get updates as soon as you redeploy the server.

> 🪧 **Agent support:** Skills over MCP is a brand-new feature, supported in VS Code 1.147+ and Claude Code Desktop. Check [caniuse.dev](https://caniuse.dev/) for other agents.

1. Move the skill folder next to your server, so that your agent doesn't also load it from the project skills folder:

    ```bash
    mkdir -p servers/skills
    ```

    For GitHub Copilot:

    ```bash
    mv .agents/skills/event-shopping-planner servers/skills/
    ```

    For Claude Code:

    ```bash
    mv .claude/skills/event-shopping-planner servers/skills/
    ```

2. In `servers/store_server.py`, add these imports:

    ```python
    from pathlib import Path

    from fastmcp import Skill
    from fastmcp.skills.provider import SkillCatalogProvider
    ```

3. After the line that creates `mcp`, load the skill folder and add it to the server:

    ```python
    SKILL_DIR = Path(__file__).parent / "skills" / "event-shopping-planner"
    mcp.add_provider(SkillCatalogProvider([Skill.from_directory(SKILL_DIR)]))
    ```

4. Restart the server: stop it (Ctrl+C) and start it again.

    ```bash
    uv run servers/store_server.py
    ```

5. Check the skill's files with the Inspector CLI. Each file is served as a `skill://` resource:

    ```bash
    npx @modelcontextprotocol/inspector --cli http://localhost:8420/mcp --transport http --method resources/list
    ```

    You should see `skill://` resources for `SKILL.md`, the quantity guide, and a `_manifest` that lists the skill's files. You'll also see a `ui://` resource: that's the HTML for your inventory chart app from Exercise 3.

6. Reconnect your agent, and send the brunch prompt from Step 3 again:

    - **GitHub Copilot in VS Code**: Select **Restart** above the `product-store` server in `.mcp.json`, and start a new chat. VS Code should ask whether to allow skills from the `product-store` server. Select **Allow Once**, and the agent follows the skill just like it did from disk.

        <img src="docs/screenshot_vscode_mcp_skill_consent.png" alt="Screenshot of VS Code asking Allow Skills from product-store, with Allow Once and Not Now buttons" width="450">

    - **Claude Code Desktop**: Start a new session. Claude Code runs the skill as `product-store:event-shopping-planner`, and reads the quantity guide as a `skill://` resource from the server.

---

## Take it further

- **Write a skill for another server.** Write a skill that uses the Microsoft Learn MCP server from Exercise 1, such as one that answers questions with citations to the official documentation.
- **Add a script.** Skills can bundle scripts in a `scripts/` folder. Add a Python script that calculates the quantities from the guest count, and instruct the agent to run it with `uv run`.
- **Install a third-party skill.** Browse skills that others have shared, such as [Anthropic's skills](https://github.com/anthropics/skills) or [Awesome Copilot](https://github.com/github/awesome-copilot), and try one out.

---

## Related reading

- [Agent Skills specification](https://agentskills.io/specification)
- [Agent skills in VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills)
- [Agent skills in GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)
- [Skills in Claude Code](https://code.claude.com/docs/en/skills)
- [Skills over MCP in FastMCP](https://gofastmcp.com/servers/skills)
- [Skills over MCP are now available in VS Code](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/skills-over-mcp-are-now-available-in-vs-code/4574580)
