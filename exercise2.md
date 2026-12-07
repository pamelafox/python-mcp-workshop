# Exercise 2: Build your own MCP server

In this exercise, you'll build an MCP server from scratch using [FastMCP](https://gofastmcp.com/). You'll create your own **store** server — selling whatever products you want — with tools for browsing and buying. Then you'll test it with your coding agent and MCP developer tools.

- [Step 1: Create the server skeleton](#step-1-create-the-server-skeleton)
- [Step 2: Design your inventory](#step-2-design-your-inventory)
- [Step 3: Add a tool to list products](#step-3-add-a-tool-to-list-products)
- [Step 4: Add a tool to buy a product](#step-4-add-a-tool-to-buy-a-product)
- [Step 5: Run the server over HTTP](#step-5-run-the-server-over-http)
- [Step 6: Test with your coding agent](#step-6-test-with-your-coding-agent)
- [Step 7: Test with MCP Inspector or MCPJam](#step-7-test-with-mcp-inspector-or-mcpjam)
- [Take it further](#take-it-further)

---

## Step 1: Create the server skeleton

Create a file called `servers/store_server.py` with the following starter code:

```python
import logging
from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

logging.basicConfig(level=logging.WARNING, format="%(asctime)s - %(message)s")
logger = logging.getLogger("StoreMCP")
logger.setLevel(logging.INFO)

mcp = FastMCP("________")  # TODO: Name your store!

# In-memory product inventory: name -> {price, quantity}
INVENTORY = {
    # TODO: Add your products here (Step 2)
}

# TODO: Add your tools here (Steps 3 and 4)


if __name__ == "__main__":
    logger.info("Store MCP server starting (HTTP mode on port 8420)")
    mcp.run(transport="http", host="127.0.0.1", port=8420)
```

---

## Step 2: Design your inventory

Fill in the `INVENTORY` dictionary with **your own products**. Pick a theme — here are some ideas:

| Theme | Example products |
| --- | --- |
| Bakery | Croissant, Sourdough Loaf, Cinnamon Roll |
| Bookshop | Python Crash Course, Designing Data-Intensive Applications |
| Plant Shop | Monstera, Snake Plant, Pothos |
| Coffee Roaster | Ethiopian Yirgacheffe, Colombian Supremo |
| Record Store | Kind of Blue (Miles Davis), Rumours (Fleetwood Mac) |

Each product needs a `price` and `quantity`. For example:

```python
INVENTORY = {
    "Croissant": {"price": 3.50, "quantity": 40},
    # ...
}
```

Add at least 3–5 products.

Give your store a name too, by updating the `FastMCP("________")` line to match your theme (e.g. `FastMCP("Bake & Take")`).

---

## Step 3: Add a tool to list products

A **tool** is a function that the agent can decide to call. In FastMCP, you turn a Python function into a tool with the `@mcp.tool` decorator. The function name, docstring, and type annotations become the tool's name, description, and schema.

Add a tool that returns the current product listings. Here's the structure — fill in the implementation:

```python
@mcp.tool
async def list_products() -> # TODO: return type:
    """List all available products with their prices and stock levels."""
    # TODO: Return the inventory
```

---

## Step 4: Add a tool to buy a product

Add a tool that "buys" a product by reducing its quantity in the inventory. Fill in the arguments and implementation:

```python
@mcp.tool
async def buy_product(
    # TODO: Add arguments for this tool using Annotated types.
    # What does the LLM need to provide to buy a product?
    # Hint: You'll need at least a product name and a quantity.
) -> # TODO: return type:
    """Buy a product from the store, reducing its inventory."""
    # TODO: Implement the buy logic:
    # 1. Check if the product exists in INVENTORY
    # 2. Check if there's enough stock
    # 3. Reduce the quantity and return a success message
```

Each argument should use `Annotated[type, "description"]` so the LLM knows what to pass. For reference, see the `add_expense` tool in the [expenses demo server](servers/expenses_tracker.py).

Don't trust the LLM to always send sensible arguments! Make sure that:

- The quantity must be at least 1. You can put that constraint right in the schema with Pydantic's `Field`: `Annotated[int, Field(description="...", ge=1)]`. FastMCP rejects invalid arguments before your function runs.
- Unknown products and insufficient stock raise a `ToolError`, so the agent gets a clear error message that it can act on.

---

## Step 5: Run the server over HTTP

Start the server:

```bash
uv run servers/store_server.py
```

You should see output like:

```text
Store MCP server starting (HTTP mode on port 8420)
```

The server is now listening at `http://localhost:8420/mcp`, using the **Streamable HTTP** transport. Leave it running in this terminal, and open a new terminal for any other commands.

---

## Step 6: Test with your coding agent

With the server running, add it to your coding agent from Exercise 1.

### GitHub Copilot in VS Code

1. Add the server to `.mcp.json`, alongside any servers from Exercise 1:

    ```json
    {
      "mcpServers": {
        "product-store": {
          "type": "http",
          "url": "http://localhost:8420/mcp"
        }
      }
    }
    ```

2. Select "Start" from the CodeLens menu above the server entry.

3. Confirm that Copilot can see your tools by asking "What tools do you have from the product-store MCP server?" It should describe tools for listing and buying products.

4. Try a prompt like "What products are available in the store?" Make sure that Copilot uses the MCP server to answer the question, **not** the local file. If you don't see an MCP tool call, close the `store_server.py` file and start a new chat so that Copilot doesn't base its answer off the file itself. When Copilot asks for permission to run a tool, select **Allow in this Session**, like you did in Exercise 1.

### Claude Code Desktop

1. Add the server to `.mcp.json`, alongside any servers from Exercise 1. Use a text editor other than Claude Code Desktop, which can't edit `.mcp.json`.

    ```json
    {
      "mcpServers": {
        "product-store": {
          "type": "http",
          "url": "http://localhost:8420/mcp"
        }
      }
    }
    ```

2. Start a new session in Claude Code.

3. Confirm that Claude Code can see your tools by asking "What tools do you have from the product-store MCP server?" It should describe tools for listing and buying products.

4. Try a prompt like "What products are available in the store?" Make sure that Claude Code uses the MCP server to answer the question, **not** the local file. If you don't see an MCP tool call, start a new session so that Claude Code doesn't base its answer off the file itself.

### Buy products

Once your agent can list products, ask it to buy one of them, replacing `croissants` with a product from your inventory:

```text
Buy 2 croissants
```

The agent should call the `buy_product` tool, and report the total price and remaining stock. Ask what products are available again to see the updated stock.

Then try to break it. Ask it to buy a product that doesn't exist, or more items than are in stock, and watch how the agent handles the errors:

```text
Buy 3 unicorn cupcakes
```

```text
Buy 1000 croissants
```

> 🔁 **Restarting:** Whenever you change the server code, stop the server (Ctrl+C) and start it again. Your agent may also need to reconnect: in VS Code, select **Restart** above the server in `.mcp.json`; in Claude Code Desktop, start a new session. The inventory is stored in memory, so restarting also resets the stock.

---

## Step 7: Test with MCP Inspector or MCPJam

Developer tools let you test your server directly, without an LLM deciding what to call. A good debugging loop is: server logs first, then a developer tool, and finally a coding agent.

### MCP Inspector

[MCP Inspector](https://github.com/modelcontextprotocol/inspector) is the official tool for inspecting tools, resources, prompts, and raw MCP messages.

1. Find the URL of your server:

   - **Local**: Use `http://localhost:8420/mcp`.
   - **GitHub Codespaces**: The Inspector runs in your browser, so it needs your server's forwarded URL:
     1. In the bottom panel, open the **Ports** tab, and find the row named **Product Store MCP Server (8420)**.
     2. Right-click the row, and select **Port Visibility** → **Public**.
     3. Right-click the row again, and select **Copy Local Address**. Your server's URL is that address followed by `/mcp`, like `https://your-codespace-name-8420.app.github.dev/mcp`.

        ![Screenshot of the Ports tab with the Product Store MCP Server port set to Public](docs/screenshot_codespaces_ports.png)

     > 🔒 A public port lets anyone with the URL call your server's tools. When you're done testing, set the port visibility back to **Private**.

2. In a new terminal (keep the server running), launch the Inspector, and open it in your browser:

   ```bash
   npx @modelcontextprotocol/inspector
   ```

3. In the **Servers** tab, select **Add Servers** → **Add manually**.

   <img src="docs/screenshot_inspector_add_server.png" alt="Screenshot of the Add Servers menu with the Add manually option" width="500">

4. Give the server an ID, like `product-store`. Select the `streamable-http` transport, enter your server's URL, and then select **Save**.

   <img src="docs/screenshot_inspector_edit_server.png" alt="Screenshot of the Edit server dialog with the server ID, the streamable-http transport, and a Codespaces URL" width="500">

5. Open the **Tools** tab to see your `list_products` and `buy_product` tools. Select `list_products` first, and select **Execute Tool** to see your products, so you have their exact names. Then select `buy_product`, fill in a product name and quantity, and select **Execute Tool** to see the result. Try a quantity of `0` to see the validation error.

   ![Screenshot of the Tools tab with the result of a buy_product call](docs/screenshot_inspector_tool_result.png)

### Inspector CLI

The Inspector also has a command-line mode, which runs in your terminal, so it works with `localhost` everywhere, including Codespaces:

```bash
npx @modelcontextprotocol/inspector --cli http://localhost:8420/mcp --transport http --method tools/list
```

```bash
npx @modelcontextprotocol/inspector --cli http://localhost:8420/mcp --transport http --method tools/call --tool-name TOOL_NAME --tool-arg PARAM_1=VALUE_1 PARAM_2=VALUE_2
```

The first command lists your tools, including their parameter names. In the second command, replace `TOOL_NAME` with one of your tools, and the `PARAM=VALUE` pairs with that tool's parameter names and values. For example: `--tool-name buy_product --tool-arg name=Croissant quantity=2`.

### MCPJam

[MCPJam](https://www.mcpjam.com/) is a web-based MCP playground that lets you interact with your server through a chat-like UI. It's a nice middle ground between the raw Inspector and a full coding agent.

> 🪧 **Note:** MCPJam and MCP Inspector both use port 6274, so stop MCP Inspector (Ctrl+C in its terminal) before you start MCPJam.

1. In a new terminal (keep the server running), launch MCPJam:

   ```bash
   npx @mcpjam/inspector@latest
   ```

   The terminal prints a link with a token, like `http://127.0.0.1:6274/#token=...`.

2. Open MCPJam in your browser:

   - **Local or Dev Container**: Open the printed link.
   - **GitHub Codespaces**: Open the forwarded port 6274 from the **Ports** tab. MCPJam asks for the link from your terminal, since you're using a different address. Select **Paste the link instead**, paste the full link from the terminal, and select **Open MCPJam**. 

     <img src="docs/screenshot_mcpjam_token.png" alt="Screenshot of the MCPJam page asking for the link from the terminal, with the Paste the link instead field" width="450">

3. In the **Connect to your MCP server** dialog, enter the same URL that you used for MCP Inspector: `http://localhost:8420/mcp` locally, or the public forwarded URL ending in `/mcp` in Codespaces. Then select **Connect**.

   <img src="docs/screenshot_mcpjam_connect.png" alt="Screenshot of the Connect to your MCP server dialog with a Codespaces URL" width="450">

4. Once MCPJam shows that it's connected to your server's tools, select **Open Playground**. If MCPJam asks whether to let agents use your browser, select **Not now**.
5. In the Playground, you can see your server's tools, and chat with them using different models. Try prompts like listing products and buying products.

   ![Screenshot of the MCPJam Playground showing the list_products and buy_product tools, with chat panes for several models](docs/screenshot_mcpjam_playground.png)

---

## Take it further

If you finish early, try adding:

- A `search_products` tool that filters by keyword or maximum price
- A `restock_product` tool, with a [tool annotation](https://gofastmcp.com/servers/tools#mcp-annotations) hint that it modifies data
- A [resource](https://gofastmcp.com/servers/resources) or a [prompt](https://gofastmcp.com/servers/prompts). Most agents rarely use them directly, but MCP Apps load their UIs from resources, as you'll see in Exercise 3.
- Run the server over the stdio transport, where the agent starts the server as a subprocess: configure your agent to run `uv run fastmcp run servers/store_server.py`
