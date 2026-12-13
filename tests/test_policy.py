from agentguard.policy.policy_engine import evaluate_policy


def test_allowed_customer_tool():

    result = evaluate_policy("customer_support", "customer_lookup", "read")

    assert result["decision"] == "ALLOW"


def test_unauthorized_tool():

    result = evaluate_policy("customer_support", "transaction_lookup", "read")

    assert result["decision"] == "DENY"


def test_unauthorized_action():

    result = evaluate_policy("customer_support", "customer_lookup", "delete")

    assert result["decision"] == "DENY"


def test_unknown_agent():

    result = evaluate_policy("unknown_agent", "customer_lookup", "read")

    assert result["decision"] == "DENY"


def test_financial_analyst_access():

    result = evaluate_policy("financial_analyst", "transaction_lookup", "read")

    assert result["decision"] == "ALLOW"


def test_hr_assistant_access():

    result = evaluate_policy("hr_assistant", "leave_management", "submit_leave")

    assert result["decision"] == "ALLOW"
