import logging
from typing import Annotated

from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from mcp.types import ElicitRequest, ElicitRequestFormParams, InputRequiredResult
from prefab_ui.app import PrefabApp
from prefab_ui.components import Column, Heading
from prefab_ui.components.charts import BarChart, ChartSeries
from pydantic import Field

logging.basicConfig(level=logging.WARNING, format="%(asctime)s - %(message)s")
logger = logging.getLogger("StoreMCP")
logger.setLevel(logging.INFO)

mcp = FastMCP("Bake & Take")

# In-memory product inventory: name -> {price, quantity}
INVENTORY = {
    "Croissant": {"price": 3.50, "quantity": 40},
    "Sourdough Loaf": {"price": 8.00, "quantity": 12},
    "Cinnamon Roll": {"price": 4.25, "quantity": 20},
    "Blueberry Muffin": {"price": 3.00, "quantity": 35},
}


@mcp.tool
async def list_products() -> dict:
    """List all available products with their prices and stock levels."""
    return INVENTORY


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


if __name__ == "__main__":
    logger.info("Store MCP server starting (HTTP mode on port 8420)")
    mcp.run(transport="http", host="127.0.0.1", port=8420)
