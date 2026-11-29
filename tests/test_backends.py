from support_agent import backends


def test_order_lookup_case_insensitive():
    assert backends.get_order(" a1001 ")["status"] == "SHIPPED"
    assert backends.get_order("nope") is None


def test_refund_approved_under_limit():
    assert backends.process_refund("A1001", 50, "damaged").status == "APPROVED"


def test_refund_escalates_over_limit():
    assert backends.process_refund("A1002", 200, "unwanted").status == "ESCALATE"


def test_refund_rejects_bad_input():
    assert backends.process_refund("A1001", 500, "x").status == "REJECTED"
    assert backends.process_refund("A1001", -1, "x").status == "REJECTED"
    assert backends.process_refund("ZZZ", 10, "x").status == "REJECTED"


def test_kb_search():
    assert any("30 days" in h for h in backends.search_kb("what is your refund policy"))
    assert backends.search_kb("zzzz qqqq") == []


def test_ticket_priority_normalised():
    assert backends.open_ticket("x", "bogus").priority == "normal"
    assert backends.open_ticket("x", "urgent").ticket_id.startswith("TCK-")
