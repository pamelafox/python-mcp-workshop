# Exercise 3: Add an MCP App UI to your server

In this exercise, you'll add a visual UI to your store server from [Exercise 2](exercise2.md) using [Prefab UI](https://gofastmcp.com/apps/prefab), an interactive component library for FastMCP apps. Instead of returning plain text, your tool will render a chart directly in the conversation. Then you'll use elicitation to ask the user to confirm purchases.

- [Step 1: Add an inventory chart tool](#step-1-add-an-inventory-chart-tool)
- [Step 2: Purchase confirmation with elicitation](#step-2-purchase-confirmation-with-elicitation)
- [Take it further](#take-it-further)
- [Related reading](#related-reading)

> 🪧 **Agent support:** MCP Apps and elicitation are newer MCP features, so not every agent supports them yet. GitHub Copilot in VS Code (including Codespaces) and MCPJam support both. Terminal-based agents can't render app UIs, so they'll show the tool's text fallback instead. Check the [MCP client feature matrix](https://modelcontextprotocol.io/clients) for your agent.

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

Restart the server:

```bash
uv run servers/store_server.py
```

Ask your coding agent:

```text
Show me the inventory chart
```

If the agent supports MCP Apps, you should see an interactive bar chart rendered inline in the conversation:

![Inventory chart showing bar chart of product stock levels](docs/screenshot_inventorychart.png)

Try buying an available product, then viewing the chart again to see the updated quantities.

Behind the scenes, the tool's metadata points at a `ui://` resource containing the app's HTML. The agent host fetches that resource, renders it in a sandboxed iframe, and passes the tool result into it. You can see that resource listed in MCP Inspector under **Resources**.

---

## Step 2: Purchase confirmation with elicitation

Right now, the agent can spend your money without asking! Instead of buying immediately, have the server ask the user to confirm the purchase. This uses [elicitation](https://gofastmcp.com/servers/elicitation), a way for the server to request structured input from the user in the middle of a tool call.

Add these imports at the top of your file:

```python
from fastmcp import Context
from pydantic import BaseModel
```

Define a response model for the confirmation form:

```python
class PurchaseConfirmation(BaseModel):
    confirm: bool = Field(title="Confirm purchase", description="Approve this transaction?")
```

Then modify `buy_product` to accept a `ctx: Context` parameter, and ask for confirmation before completing the purchase. FastMCP fills in `ctx` automatically, and it doesn't show up in the tool's schema.

```python
@mcp.tool
async def buy_product(
    name: Annotated[str, "Name of the product to buy"],
    quantity: Annotated[int, Field(description="Number of items to buy", ge=1)],
    ctx: Context,
) -> str:
    """Buy a product from the store, with user confirmation."""
    if name not in INVENTORY:
        raise ToolError(f"'{name}' is not available in the store.")
    product = INVENTORY[name]
    if product["quantity"] < quantity:
        raise ToolError(f"Only {product['quantity']} units of '{name}' are in stock.")
    total = product["price"] * quantity

    # Ask the user to confirm before purchasing
    response = await ctx.elicit(
        message=f"Buy {quantity}x {name} for ${total:.2f}?",
        response_type=PurchaseConfirmation,
    )
    if response.action != "accept" or not response.data.confirm:
        return "Purchase cancelled."

    # Check the stock again, since another purchase may have happened while waiting for the user
    if product["quantity"] < quantity:
        raise ToolError(f"Only {product['quantity']} units of '{name}' are in stock.")
    product["quantity"] -= quantity
    return f"Purchased {quantity}x {name} for ${total:.2f}. Remaining stock: {product['quantity']}."
```

Restart the server, then ask your coding agent to purchase an available item. If the agent supports elicitation, it should display a confirmation form:

![Dialog to confirm purchasing item](docs/screenshot_vscode_elicitation.png)

You can accept, decline, or cancel, and the tool should respond based on the choice.

> 🪧 **Note:** This workshop uses FastMCP 3.x, where `ctx.elicit()` works with the MCP protocol versions that today's agents speak. In the 2026-07-28 version of the MCP protocol, servers can no longer send requests in the middle of a tool call. Instead, a tool returns an "input required" result, and the client calls the tool again with the user's answers. FastMCP 4.x supports that newer [guard pattern](https://gofastmcp.com/servers/elicitation#elicitation-on-the-modern-protocol).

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
- **Multi-step checkout**: Chain elicitations: confirm items → ask for gift wrap → ask for delivery date.
- **Discount code**: Optionally elicit a promo code with a free-text response, then apply a discount if it matches.

For a complete example that combines tools, a resource, a prompt, elicitation, and an app, see the [expenses tracker server](servers/expenses_tracker.py).

---

## Related reading

- [MCP Apps overview](https://gofastmcp.com/apps/overview): Other ways to build apps (FastMCPApp, Generative UI, custom HTML)
- [Prefab UI docs](https://gofastmcp.com/apps/prefab): Full component reference (charts, tables, forms, state, reactivity)
- [Prefab patterns](https://gofastmcp.com/apps/patterns): Dashboards, data tables, and more examples
- [Elicitation](https://gofastmcp.com/servers/elicitation): Server-initiated user input requests
- [MCP Apps specification](https://modelcontextprotocol.io/extensions/apps/overview): How apps work at the protocol level
