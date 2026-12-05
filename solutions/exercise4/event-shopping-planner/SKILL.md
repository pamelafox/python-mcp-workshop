---
name: event-shopping-planner
description: Plan and buy products from the product-store MCP server for an event, such as a party, brunch, or team meeting, for a given number of guests and budget. Use when the user asks what to buy for an event or wants to shop for a group.
---

# Event shopping planner

Plan a shopping order for an event using the product-store MCP server tools.

## Workflow

1. **Gather the details.** Find the type of event, the number of guests, and the budget in the user's request. If the number of guests or the budget is missing, ask the user before calling any tools.
2. **Check the inventory.** Call the `list_products` tool. Never guess product names, prices, or stock levels.
3. **Plan the quantities.** Read [the quantity guide](references/quantity-guide.md), then choose products that suit the event, and a quantity of each that follows the guide.
4. **Fit the budget and stock.** Make sure that the total cost is within the budget and that no quantity exceeds the available stock. If the plan doesn't fit, reduce quantities or swap products, and explain the trade-off.
5. **Present the plan.** Show a table with the columns Product, Quantity, Unit price, and Subtotal, followed by the total cost and the remaining budget.
6. **Buy only after approval.** Ask the user to approve the plan. Only after they approve, call `buy_product` once for each product in the plan. If a purchase fails, report the error, and ask the user before changing the plan.
7. **Wrap up.** Summarize what was purchased and the total spent. If the `show_inventory_chart` tool is available, call it to show the remaining stock.

## Rules

- Use only the product-store MCP tools for inventory and purchases. Don't read or edit the server's source code to answer questions about the store.
- Never call `buy_product` before the user approves the plan.
