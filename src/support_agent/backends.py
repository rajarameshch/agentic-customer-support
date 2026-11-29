"""Business logic with no agent-framework dependency (easy to unit test).

Replace the in-memory data with real CRM / OMS / ticketing / KB clients,
ideally exposed as MCP servers.
"""
from dataclasses import dataclass, field
from itertools import count

from . import config

ORDERS = {
    "A1001": {"order_id": "A1001", "status": "SHIPPED", "eta": "2 days", "total": 84.50},
    "A1002": {"order_id": "A1002", "status": "DELIVERED", "eta": None, "total": 250.00},
}

KB = [
    ("refund", "Items can be returned within 30 days of delivery for a full refund."),
    ("shipping", "Standard shipping takes 3-5 business days; express takes 1-2."),
    ("warranty", "All products carry a 12-month limited warranty."),
]

_ticket_ids = count(4821)


@dataclass
class RefundResult:
    status: str  # APPROVED | ESCALATE | REJECTED
    message: str


@dataclass
class Ticket:
    ticket_id: str
    summary: str
    priority: str
    log: list = field(default_factory=list)


def get_order(order_id: str) -> dict | None:
    return ORDERS.get(order_id.strip().upper())


def search_kb(query: str, top_k: int = 3) -> list[str]:
    words = {w for w in query.lower().split() if len(w) > 2}
    scored = [(sum(w in text.lower() or w in key for w in words), text) for key, text in KB]
    return [t for s, t in sorted(scored, reverse=True) if s > 0][:top_k]


def process_refund(order_id: str, amount: float, reason: str) -> RefundResult:
    """Policy is enforced in code, never only in the prompt."""
    order = get_order(order_id)
    if order is None:
        return RefundResult("REJECTED", f"Order {order_id} not found.")
    if amount <= 0 or amount > order["total"]:
        return RefundResult("REJECTED", f"Invalid amount {amount}; order total is {order['total']}.")
    if amount > config.REFUND_AUTO_LIMIT:
        return RefundResult(
            "ESCALATE", f"Refund {amount} exceeds auto limit {config.REFUND_AUTO_LIMIT}; needs human approval."
        )
    return RefundResult("APPROVED", f"Refund of {amount} for {order['order_id']} approved. Reason: {reason}")


def open_ticket(summary: str, priority: str = "normal") -> Ticket:
    if priority not in {"low", "normal", "high", "urgent"}:
        priority = "normal"
    return Ticket(f"TCK-{next(_ticket_ids)}", summary, priority)
