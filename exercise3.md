# Exercise 3: Add an MCP App UI and elicitation to your server

In this exercise, you'll add a visual UI to your store server from [Exercise 2](exercise2.md) using [Prefab UI](https://gofastmcp.com/apps/prefab), an interactive component library for FastMCP apps. Instead of returning plain text, your tool will render a chart directly in the conversation. Then you'll use elicitation to ask the user to confirm purchases.

- [Step 1: Add an inventory chart tool](#step-1-add-an-inventory-chart-tool)
- [Step 2: Purchase confirmation with elicitation](#step-2-purchase-confirmation-with-elicitation)
- [Take it further](#take-it-further)
- [Related reading](#related-reading)

> 🪧 **Agent support:** MCP Apps and elicitation are newer MCP features, so not every agent supports them yet. GitHub Copilot in VS Code (including Codespaces) and MCPJam support both. Terminal-based agents can't render app UIs, so they'll show the tool's text fallback instead. Check the [MCP client feature matrix](https://modelcontextprotocol.io/clients) for your agent.

> 🏃 **Catching up?** If you didn't finish Exercise 2, start from the solution:
>
> ```bash
> mkdir -p servers
> cp solutions/exercise2/store_server.py servers/store_server.py
> ```

---

## Step 1: Add an inventory chart tool

Add a new tool to your `servers/store_server.py` that shows inventory levels as a bar chart. Add these imports at the top of your file:

```python
from prefab_ui.app import PrefabApp
from prefab_ui.components import Column, Heading
from prefab_ui.components.charts import BarChart, ChartSeries
```

Then add this tool. The `app=True` argument tells FastMCP that the tool returns a UI, and the `PrefabApp` return value describes what to render:

```python
@mcp.tool(app=True)
def show_inventory_chart() -> PrefabApp:
    """Show current inventory levels as an interactive bar chart."""
    data = [{"product": name, "quantity": info["quantity"]} for name, info in INVENTORY.items()]

    with Column(gap=4, css_class="p-6") as view:
        Heading("Inventory Levels")
        BarChart(
            data=data,
            series=[ChartSeries(data_key="quantity", label="In Stock")],
            x_axis="product",
        )

    return PrefabApp(view=view)
```

Restart the server: stop it (Ctrl+C) and start it again.

```bash
uv run servers/store_server.py
```

Then reconnect your agent, so that it sees the new tool. In VS Code, select **Restart** above the `product-store` server in `.mcp.json`. In Claude Code Desktop or Codex, start a new session.

Ask your coding agent:

```text
Show me the inventory chart
```

If the agent supports MCP Apps, you should see an interactive bar chart rendered inline in the conversation:

![Inventory chart showing bar chart of product stock levels](docs/screenshot_inventorychart.png)

<details>
<summary>What it looks like in Claude Code Desktop</summary>

<img src="docs/screenshot_claudedesktop_inventorychart.png" alt="Inventory chart rendered inline in Claude Code Desktop" width="500">

</details>

Try buying an available product, then viewing the chart again to see the updated quantities.

Behind the scenes, the tool's metadata points at a `ui://` resource containing the app's HTML. The agent host fetches that resource, renders it in a sandboxed iframe, and passes the tool result into it. You can see that resource listed in MCP Inspector under **Resources**.

---

## Step 2: Purchase confirmation with elicitation

Right now, the agent can spend your money without asking! Instead of buying immediately, have the server ask the user to confirm the purchase. This uses [elicitation](https://gofastmcp.com/servers/elicitation), a way for the server to request structured input from the user while handling a tool call.

Elicitation takes two round trips between the agent and your server:

1. The agent calls `buy_product`. Instead of a normal result, the tool returns an `InputRequiredResult` that describes the form to show the user.
2. The agent's host shows the form to the user, and collects their answer.
3. The agent calls `buy_product` again, with the same arguments plus the user's answer. The tool runs again from the top, reads the answer from `ctx.input_responses`, and completes (or cancels) the purchase.

Add these imports at the top of your file:

```python
from fastmcp import Context
from mcp.types import ElicitRequest, ElicitRequestFormParams, InputRequiredResult
```

Then modify `buy_product` to accept a `ctx: Context` parameter, and to ask for confirmation before completing the purchase. FastMCP fills in `ctx` automatically, and it doesn't show up in the tool's schema.

```python
@mcp.tool
async def buy_product(
    name: Annotated[str, "Name of the product to buy"],
    quantity: Annotated[int, Field(description="Number of items to buy", ge=1)],
    ctx: Context,
) -> str | InputRequiredResult:
    """Buy a product from the store, with user confirmation."""
    if name not in INVENTORY:
        raise ToolError(f"'{name}' is not available in the store.")
    product = INVENTORY[name]
    if product["quantity"] < quantity:
        raise ToolError(f"Only {product['quantity']} units of '{name}' are in stock.")
    total = product["price"] * quantity

    # First round: no answers yet, so ask the user to confirm with a form
    if ctx.input_responses is None:
        form = ElicitRequestFormParams(
            message=f"Buy {quantity}x {name} for ${total:.2f}?",
            requested_schema={
                "type": "object",
                "properties": {"confirm": {"type": "boolean", "title": "Confirm purchase"}},
                "required": ["confirm"],
            },
        )
        return InputRequiredResult(
            result_type="input_required",
            input_requests={"confirm": ElicitRequest(method="elicitation/create", params=form)},
        )

    # Second round: the client called again with the user's answer
    answer = ctx.input_responses["confirm"]
    if answer.action != "accept" or not answer.content["confirm"]:
        return "Purchase cancelled."
    product["quantity"] -= quantity
    return f"Purchased {quantity}x {name} for ${total:.2f}. Remaining stock: {product['quantity']}."
```

The `requested_schema` is a JSON schema describing the form fields, which the host renders as a form. The `"confirm"` key in `input_requests` is how the tool finds the user's answer in `ctx.input_responses` in the second round.

Since the tool runs again from the top in the second round, it checks the stock again, in case another purchase happened while the user was deciding.

Restart the server and reconnect your agent, like you did in Step 1. Then ask your coding agent to purchase an available item. If the agent supports elicitation, it should display a confirmation form:

![Dialog to confirm purchasing item](docs/screenshot_vscode_elicitation.png)

<details>
<summary>What it looks like in Claude Code Desktop</summary>

<img src="docs/screenshot_claudedesktop_elicitation.png" alt="Confirmation form from product-store in Claude Code Desktop" width="500">

</details>

You can accept, decline, or cancel, and the tool should respond based on the choice. In the server logs, you'll see two requests for each purchase.

<details>
<summary>Getting an error that mentions <code>2025-11-25</code> or another protocol version?</summary>

Your agent is using an older version of the MCP protocol, where the server sends the elicitation request in the middle of the tool call instead. FastMCP supports both versions, but each version needs its own code. To support both, check the protocol version that the agent negotiated. Add this code right before the `# First round` comment, so that older versions use `ctx.elicit()` instead:

```python
    if ctx.request_context.protocol_version < "2026-07-28":
        result = await ctx.elicit(
            f"Buy {quantity}x {name} for ${total:.2f}?", response_type=bool, response_title="Confirm purchase"
        )
        if result.action != "accept" or not result.data:
            return "Purchase cancelled."
        product["quantity"] -= quantity
        return f"Purchased {quantity}x {name} for ${total:.2f}. Remaining stock: {product['quantity']}."
```

The [expenses tracker server](servers/expenses_tracker.py) uses this approach.

</details>

---

## Take it further

If you finish early, try one of these ideas.

**Apps:**

- **Product catalog with cards**: Display products as styled cards with prices and stock badges. Useful components: `Grid`, `Card`, `CardContent`, `Text`, `Badge`, `Separator`.
- **Sales dashboard**: Track purchases in a list and render them as a `Table` or a `LineChart` of revenue over time.
- **Filterable inventory**: Add a search `Input` and a `Select` for category, with reactive state to filter the displayed products.
- **Restock form**: Use `Form`, `Input`, and `Button` components to let the user add stock to a product directly from the UI.

**Elicitations:**

- **Quantity adjustment**: If the requested quantity exceeds stock, elicit the user to pick a smaller quantity instead of failing.
- **Shipping address**: Before completing a purchase, elicit a structured address (multiple fields in one Pydantic model).
- **Multi-step checkout**: Chain elicitations across rounds: confirm items → ask for gift wrap → ask for delivery date. Use `request_state` to carry earlier answers forward, as shown in the [FastMCP elicitation docs](https://gofastmcp.com/servers/elicitation#carrying-state-across-rounds).
- **Discount code**: Optionally elicit a promo code with a free-text response, then apply a discount if it matches.

For a complete example that combines tools, a resource, a prompt, elicitation, and an app, see the [expenses tracker server](servers/expenses_tracker.py).

---

## Related reading

- [MCP Apps overview](https://gofastmcp.com/apps/overview): Other ways to build apps (FastMCPApp, Generative UI, custom HTML)
- [Prefab UI docs](https://gofastmcp.com/apps/prefab): Full component reference (charts, tables, forms, state, reactivity)
- [Prefab patterns](https://gofastmcp.com/apps/patterns): Dashboards, data tables, and more examples
- [Elicitation](https://gofastmcp.com/servers/elicitation): Requesting user input on both the current and older MCP protocol versions
- [MCP Apps specification](https://modelcontextprotocol.io/extensions/apps/overview): How apps work at the protocol level
