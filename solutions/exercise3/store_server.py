import logging
from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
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


@mcp.resource("store://inventory", mime_type="application/json")
async def inventory_resource() -> dict:
    """The store's full inventory, with prices and stock levels."""
    return INVENTORY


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
