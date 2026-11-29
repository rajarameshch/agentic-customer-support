import json

from strands import tool

from . import backends


@tool
def lookup_order(order_id: str) -> str:
    """Fetch order status, ETA and total by order ID."""
    order = backends.get_order(order_id)
    return json.dumps(order) if order else f"Order {order_id} not found."


@tool
def search_knowledge_base(query: str) -> str:
    """Search help-center articles and policies. Returns matching passages."""
    hits = backends.search_kb(query)
    return "\n".join(hits) if hits else "No relevant article found."


@tool
def issue_refund(order_id: str, amount: float, reason: str) -> str:
    """Issue a refund. Amounts over the auto-approval limit are escalated, not refunded."""
    r = backends.process_refund(order_id, amount, reason)
    return f"{r.status}: {r.message}"


@tool
def create_ticket(summary: str, priority: str = "normal") -> str:
    """Create a ticket for a human agent. priority: low | normal | high | urgent."""
    t = backends.open_ticket(summary, priority)
    return f"{t.ticket_id} created (priority={t.priority})"
