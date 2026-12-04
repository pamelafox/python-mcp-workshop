# Exercise 2: Build your own MCP server

In this exercise, you'll build an MCP server from scratch using [FastMCP](https://gofastmcp.com/). You'll create your own **store** server — selling whatever products you want — with tools for browsing and buying, a resource, and a prompt. Then you'll test it with your coding agent and MCP developer tools, over both HTTP and stdio.

- [Step 1: Create the server skeleton](#step-1-create-the-server-skeleton)
- [Step 2: Design your inventory](#step-2-design-your-inventory)
- [Step 3: Add a tool to list products](#step-3-add-a-tool-to-list-products)
- [Step 4: Add a tool to buy a product](#step-4-add-a-tool-to-buy-a-product)
- [Step 5: Run the server over HTTP](#step-5-run-the-server-over-http)
- [Step 6: Test with your coding agent](#step-6-test-with-your-coding-agent)
- [Step 7: Add a resource](#step-7-add-a-resource)
- [Step 8: Add a prompt](#step-8-add-a-prompt)
- [Step 9: Test with MCP Inspector or MCPJam](#step-9-test-with-mcp-inspector-or-mcpjam)
- [Step 10: Run the server over stdio](#step-10-run-the-server-over-stdio)
- [Take it further](#take-it-further)

> 💡 Each step has a collapsed **Solution** you can expand if you get stuck. Try writing the code yourself first!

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

# TODO: Add your tools, resource, and prompt here (Steps 3, 4, 7, and 8)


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

<details>
<summary>Solution</summary>

```python
@mcp.tool
async def list_products() -> dict:
    """List all available products with their prices and stock levels."""
    return INVENTORY
```

</details>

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

<details>
<summary>Solution</summary>

```python
@mcp.tool
async def buy_product(
    name: Annotated[str, "Name of the product to buy"],
    quantity: Annotated[int, Field(description="Number of items to buy", ge=1)],
) -> str:
    """Buy a product from the store, reducing its inventory."""
    if name not in INVENTORY:
        raise ToolError(f"'{name}' is not available in the store.")
    product = INVENTORY[name]
    if product["quantity"] < quantity:
        raise ToolError(f"Only {product['quantity']} units of '{name}' are in stock.")
    product["quantity"] -= quantity
    total = product["price"] * quantity
    return f"Purchased {quantity}x {name} for ${total:.2f}. Remaining stock: {product['quantity']}."
```

</details>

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

> 🔒 The server binds to `127.0.0.1`, so only programs on your own machine (or container) can connect to it. Your store has no authentication, so don't bind it to `0.0.0.0` on a shared network.

---

## Step 6: Test with your coding agent

With the server running, add it to your coding agent from Exercise 1.

### GitHub Copilot in VS Code

1. Add the server to `.vscode/mcp.json`, alongside any servers from Exercise 1:

    ```json
    {
      "servers": {
        "product-store": {
          "type": "http",
          "url": "http://localhost:8420/mcp"
        }
      }
    }
    ```

2. Select "Start" from the CodeLens menu above the server entry.

3. Open the "Configure tools" button from the Copilot chat, and ensure that "product-store" MCP server is enabled, with the expected tools listed.

4. Try a prompt like "What products are available in the store?" Make sure that Copilot uses the MCP server to answer the question, **not** the local file. If you don't see an MCP tool call, close the `store_server.py` file and start a new chat so that Copilot doesn't base its answer off the file itself.

### GitHub Copilot CLI

1. Add the MCP server:

   ```bash
   copilot mcp add --transport http product-store http://localhost:8420/mcp
   ```

2. Try a prompt like:

   ```bash
   copilot -i "What products are available in the store?"
   ```

### Claude Code

1. Add the MCP server:

    ```bash
    claude mcp add --transport http product-store http://localhost:8420/mcp
    ```

2. Try a prompt like:

   ```bash
   claude "What products are available in the store?"
   ```

### Codex CLI

1. Add the MCP server:

    ```bash
    codex mcp add product-store --url http://localhost:8420/mcp
    ```

2. Try a prompt like:

   ```bash
   codex "What products are available in the store?"
   ```

### Other agents

Consult your agent's documentation for adding a "remote", "HTTP", or "Streamable HTTP" MCP server, and use the URL `http://localhost:8420/mcp`.

Once the agent can list products, ask it to buy something. Then try to break it: ask it to buy a product that doesn't exist, or more items than are in stock, and watch how the agent handles the errors.

> 🔁 **Restarting:** Whenever you change the server code, stop the server (Ctrl+C) and start it again. Your agent may also need to reconnect: in VS Code, select "Restart" above the server in `mcp.json`; in CLI agents, start a new session. The inventory is stored in memory, so restarting also resets the stock.

---

## Step 7: Add a resource

A **resource** is read-only data that the server exposes at a URI. Unlike tools, resources are usually selected by the *user* (or the app) to attach as context, rather than called by the agent.

Add a resource that exposes the full inventory at the URI `store://inventory`:

```python
@mcp.resource("store://inventory", mime_type="application/json")
async def inventory_resource() -> dict:
    """The store's full inventory, with prices and stock levels."""
    # TODO: Return the inventory
```

Restart the server, then attach the resource in your agent, if it supports resources:

- **VS Code**: In the chat, select **Add Context** (📎) → **MCP Resources**, then select the inventory resource. Ask "Which product has the lowest stock?"
- **Claude Code**: Type `@product-store:` to pick the resource, then ask "Which product has the lowest stock?"

You can also read the resource from MCP Inspector or MCPJam in [Step 9](#step-9-test-with-mcp-inspector-or-mcpjam).

<details>
<summary>Solution</summary>

```python
@mcp.resource("store://inventory", mime_type="application/json")
async def inventory_resource() -> dict:
    """The store's full inventory, with prices and stock levels."""
    return INVENTORY
```

</details>

---

## Step 8: Add a prompt

A **prompt** is a reusable, parameterized message template. Users invoke prompts explicitly, typically as slash commands, and the server returns text that gets sent to the agent.

Add a prompt that asks the agent for product recommendations for an occasion and budget:

```python
@mcp.prompt
def recommend_products(
    occasion: Annotated[str, "What the products are for, like 'a birthday party'"],
    budget: Annotated[float, "Maximum amount to spend, in dollars"],
) -> str:
    """Get product recommendations for an occasion, within a budget."""
    # TODO: Return a prompt that asks the agent to look up the products
    # and recommend a combination for the occasion that fits in the budget.
```

Restart the server, then invoke the prompt, if your agent supports prompts:

- **VS Code**: Type `/mcp.product-store.recommend_products` in the chat, then fill in the arguments.
- **Claude Code**: Type `/mcp__product-store__recommend_products` followed by the arguments, like `/mcp__product-store__recommend_products "a birthday party" 25`.

The agent should call `list_products` and then make recommendations within the budget.

<details>
<summary>Solution</summary>

```python
@mcp.prompt
def recommend_products(
    occasion: Annotated[str, "What the products are for, like 'a birthday party'"],
    budget: Annotated[float, "Maximum amount to spend, in dollars"],
) -> str:
    """Get product recommendations for an occasion, within a budget."""
    return (
        f"I'm shopping for {occasion} and can spend at most ${budget:.2f}. "
        "Use the list_products tool to see what's in stock, then recommend a combination of products "
        "that fits my budget. Show the price of each item and the total."
    )
```

</details>

---

## Step 9: Test with MCP Inspector or MCPJam

Developer tools let you test your server directly, without an LLM deciding what to call. A good debugging loop is: server logs first, then a developer tool, and finally a coding agent.

### MCP Inspector

[MCP Inspector](https://github.com/modelcontextprotocol/inspector) is the official tool for inspecting tools, resources, prompts, and raw MCP messages.

> 🪧 **Note:** The Inspector web UI does not work in GitHub Codespaces, due to cross-domain issues between the forwarded Inspector UI and the forwarded MCP server port. In Codespaces, use the [Inspector CLI](#inspector-cli-works-in-codespaces) instead.

1. In a new terminal (keep the server running), launch the inspector:

   ```bash
   npx @modelcontextprotocol/inspector
   ```

2. In the Inspector UI, connect to `http://localhost:8420/mcp` using the "Streamable HTTP" transport.
3. Click **Tools** to see your `list_products` and `buy_product` tools. Click a tool, fill in any arguments, and run it to see the result. Try a quantity of `0` to see the validation error.
4. Click **Resources** to read your inventory resource, and **Prompts** to fill in your prompt.

### Inspector CLI (works in Codespaces)

The Inspector also has a command-line mode, which works anywhere, including Codespaces:

```bash
npx @modelcontextprotocol/inspector --cli http://localhost:8420/mcp --transport http --method tools/list
```

```bash
npx @modelcontextprotocol/inspector --cli http://localhost:8420/mcp --transport http --method tools/call --tool-name buy_product --tool-arg name=Croissant quantity=2
```

```bash
npx @modelcontextprotocol/inspector --cli http://localhost:8420/mcp --transport http --method resources/read --uri store://inventory
```

Replace `Croissant` with a product from your own store.

### MCPJam

[MCPJam](https://www.mcpjam.com/) is a web-based MCP playground that lets you interact with your server through a chat-like UI. It's a nice middle ground between the raw Inspector and a full coding agent.

> 🪧 **Note:** MCPJam does not work in GitHub Codespaces, for the same reason as the Inspector web UI.

1. Launch MCPJam locally (needed to access localhost servers):

   ```bash
   npx @mcpjam/inspector@latest
   ```

2. Open the "Servers" tab and select "Add Server". Add the local server at `http://localhost:8420/mcp`.
3. Open the "Tools" tab and try out the server tools.
4. Open the "Chat" tab and enter prompts like listing products and buying products.

---

## Step 10: Run the server over stdio

So far, you've run the server yourself, and the agent connected to it over HTTP. With the **stdio** transport, the *agent* starts the server as a subprocess and talks to it over standard input and output. Stdio is the most common way to run local MCP servers, since there's no port to manage.

You don't need to change any code: the `fastmcp run` command imports your `mcp` object and runs it over stdio by default. Add a second server entry to your agent that starts the server with that command:

### GitHub Copilot in VS Code

Add this server to `.vscode/mcp.json`, then select "Start" above it:

```json
"product-store-stdio": {
  "type": "stdio",
  "command": "uv",
  "args": ["run", "fastmcp", "run", "servers/store_server.py"],
  "cwd": "${workspaceFolder}"
}
```

### GitHub Copilot CLI

```bash
copilot mcp add product-store-stdio -- uv run --directory "$PWD" fastmcp run servers/store_server.py
```

### Claude Code

```bash
claude mcp add product-store-stdio -- uv run --directory "$PWD" fastmcp run servers/store_server.py
```

### Codex CLI

```bash
codex mcp add product-store-stdio -- uv run --directory "$PWD" fastmcp run servers/store_server.py
```

You can also test the stdio server with the Inspector CLI, which starts the server for you:

```bash
npx @modelcontextprotocol/inspector --cli uv run fastmcp run servers/store_server.py --method tools/list
```

Buy a product using the stdio server, then check the stock using the HTTP server. The numbers don't match! Each stdio client starts its own server process, with its own in-memory inventory, while HTTP clients share one running server. Keep that in mind when deciding which transport to use:

| | stdio | Streamable HTTP |
| --- | --- | --- |
| Who starts the server? | The agent, as a subprocess | You (or your hosting platform) |
| How many clients? | One per process | Many clients can share it |
| Good for | Local tools that access your files or machine | Shared or deployed servers |

> 🧹 When you're done comparing, remove or stop the `product-store-stdio` server so that your agent doesn't see two copies of every tool.

---

## Take it further

If you finish early, try adding:

- A `search_products` tool that filters by keyword or maximum price
- A `restock_product` tool, with a [tool annotation](https://gofastmcp.com/servers/tools#mcp-annotations) hint that it modifies data
- A [resource template](https://gofastmcp.com/servers/resources#resource-templates) like `store://products/{name}` that returns a single product
- A second prompt, like one that writes a product description for a given product
