AGENT_POLICIES = {
    "customer_support": {
        "allowed_tools": ["customer_lookup", "faq_search"],
        "allowed_actions": ["read", "search"],
    },
    "financial_analyst": {
        "allowed_tools": ["transaction_lookup", "report_generation"],
        "allowed_actions": ["read", "search", "generate"],
    },
    "hr_assistant": {
        "allowed_tools": ["employee_lookup", "leave_management"],
        "allowed_actions": ["read", "search", "submit_leave"],
    },
}
