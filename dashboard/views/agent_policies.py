import streamlit as st

from api_client import APIClient, APIClientError
from config import AGENTS


# POC display reference.
# Actual authorization decisions are made by the backend.
POLICY_REFERENCE = {
    "customer_support": {
        "tools": [
            "customer_lookup",
            "faq_search",
        ],
        "actions": [
            "read",
            "search",
        ],
    },
    "financial_analyst": {
        "tools": [
            "transaction_lookup",
            "report_generation",
        ],
        "actions": [
            "read",
            "search",
            "generate",
        ],
    },
    "hr_assistant": {
        "tools": [
            "employee_lookup",
            "leave_management",
        ],
        "actions": [
            "read",
            "search",
            "submit_leave",
        ],
    },
}


DEMO_SCENARIOS = {
    "Custom Evaluation": None,
    "Authorized Customer Lookup": {
        "agent_id": "customer_support",
        "tool_name": "customer_lookup",
        "action": "read",
    },
    "Authorized Financial Report": {
        "agent_id": "financial_analyst",
        "tool_name": "report_generation",
        "action": "generate",
    },
    "Authorized Leave Request": {
        "agent_id": "hr_assistant",
        "tool_name": "leave_management",
        "action": "submit_leave",
    },
    "Unauthorized Tool Access": {
        "agent_id": "customer_support",
        "tool_name": "transaction_lookup",
        "action": "read",
    },
    "Unauthorized Action": {
        "agent_id": "customer_support",
        "tool_name": "customer_lookup",
        "action": "delete",
    },
    "Unknown Agent": {
        "agent_id": "unknown_agent",
        "tool_name": "customer_lookup",
        "action": "read",
    },
    "Unknown Tool": {
        "agent_id": "financial_analyst",
        "tool_name": "admin_console",
        "action": "read",
    },
}


def clear_result():

    st.session_state.pop(
        "policy_result",
        None,
    )

    st.session_state.pop(
        "policy_error",
        None,
    )


def load_demo_scenario():

    scenario_name = st.session_state["policy_scenario"]

    scenario = DEMO_SCENARIOS[scenario_name]

    if scenario is not None:
        st.session_state["policy_agent"] = scenario["agent_id"]

        st.session_state["policy_tool"] = scenario["tool_name"]

        st.session_state["policy_action"] = scenario["action"]

    clear_result()


def render_policy_reference():

    st.subheader("Agent Permission Reference")

    st.caption(
        "Static reference for the current POC configuration. "
        "Actual decisions are evaluated by the backend."
    )

    columns = st.columns(3)

    for column, (agent_id, policy) in zip(
        columns,
        POLICY_REFERENCE.items(),
        strict=True,
    ):
        with column:
            with st.container(border=True):
                st.markdown(f"**{agent_id}**")

                st.caption("Allowed Tools")

                for tool_name in policy["tools"]:
                    st.text(f"✓ {tool_name}")

                st.caption("Allowed Actions")

                for action in policy["actions"]:
                    st.text(f"✓ {action}")


def render_selected_permissions(agent_id: str):

    policy = POLICY_REFERENCE.get(agent_id)

    with st.expander(
        "Selected Agent Permissions",
        expanded=True,
    ):
        if policy is None:
            st.warning(
                "No permissions found in the dashboard reference for this agent."
            )

            return

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Allowed Tools**")

            for tool_name in policy["tools"]:
                st.text(f"✓ {tool_name}")

        with col2:
            st.markdown("**Allowed Actions**")

            for action in policy["actions"]:
                st.text(f"✓ {action}")


def execute_policy(
    agent_id: str,
    tool_name: str,
    action: str,
):

    clear_result()

    agent_id = agent_id.strip()
    tool_name = tool_name.strip()
    action = action.strip()

    if not all([agent_id, tool_name, action]):
        st.session_state["policy_error"] = (
            "Agent ID, tool name and action are required."
        )

        return

    client = APIClient()

    try:
        with st.spinner("Evaluating agent permissions..."):
            result = client.evaluate_policy(
                agent_id=agent_id,
                tool_name=tool_name,
                action=action,
            )

        st.session_state["policy_result"] = result

    except APIClientError as error:
        st.session_state["policy_error"] = str(error)


def render_policy_result(result: dict):

    st.subheader("Policy Evaluation Result")

    decision = result["decision"]

    reason = result["reason"]

    if decision == "ALLOW":
        st.success("ALLOW: Requested operation is authorized.")

    elif decision == "DENY":
        st.error("DENY: Requested operation is not authorized.")

    else:
        st.warning(f"Unexpected policy decision: {decision}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Agent ID",
        result["agent_id"],
    )

    col2.metric(
        "Requested Tool",
        result["tool_name"],
    )

    col3.metric(
        "Requested Action",
        result["action"],
    )

    st.markdown("**Decision Reason**")

    with st.container(border=True):
        st.text(reason)

    st.caption("Policy evaluation only. No tool was executed by this operation.")

    with st.expander("API Response"):
        st.json(result)


def render():

    st.title("Agent Policies")

    st.caption("Evaluate agent-level authorization for tools and actions.")

    st.info("AgentGaurd follows a deny-by-default authorization policy.")

    render_policy_reference()

    st.divider()

    st.subheader("Policy Evaluation Playground")

    st.selectbox(
        "Demonstration Scenario",
        options=list(DEMO_SCENARIOS),
        key="policy_scenario",
        on_change=load_demo_scenario,
    )

    defaults = {
        "policy_agent": AGENTS[0],
        "policy_tool": "customer_lookup",
        "policy_action": "read",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    st.caption("Select a demonstration scenario or enter custom values below.")

    agent_id = st.text_input(
        "Agent ID",
        key="policy_agent",
        max_chars=100,
        on_change=clear_result,
    )

    col1, col2 = st.columns(2)

    with col1:
        tool_name = st.text_input(
            "Tool Name",
            key="policy_tool",
            max_chars=100,
            on_change=clear_result,
        )

    with col2:
        action = st.text_input(
            "Action",
            key="policy_action",
            max_chars=100,
            on_change=clear_result,
        )

    render_selected_permissions(agent_id.strip())

    col3, col4 = st.columns([3, 1])

    with col3:
        evaluate = st.button(
            "Evaluate Policy",
            type="primary",
            use_container_width=True,
            disabled=not all(
                [
                    agent_id.strip(),
                    tool_name.strip(),
                    action.strip(),
                ]
            ),
        )

    with col4:
        st.button(
            "Clear Results",
            use_container_width=True,
            on_click=clear_result,
        )

    if evaluate:
        execute_policy(
            agent_id=agent_id,
            tool_name=tool_name,
            action=action,
        )

    error = st.session_state.get("policy_error")

    if error:
        st.divider()

        st.error(error)

    result = st.session_state.get("policy_result")

    if result:
        st.divider()

        render_policy_result(result)
