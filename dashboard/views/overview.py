import pandas as pd
import streamlit as st
from api_client import APIClient, APIClientError


def render_request_metrics(usage: dict):

    st.subheader("Gateway Request Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Requests",
        f"{usage['total_requests']:,}",
    )

    col2.metric(
        "Successful Requests",
        f"{usage['successful_requests']:,}",
    )

    col3.metric(
        "Rejected Requests",
        f"{usage['rejected_requests']:,}",
    )

    col4.metric(
        "Failed Requests",
        f"{usage['failed_requests']:,}",
    )

    total = usage["total_requests"]

    if total > 0:
        success_rate = usage["successful_requests"] / total

        st.progress(
            success_rate,
            text=f"Request success rate: {success_rate:.1%}",
        )

    else:
        st.info("No gateway requests recorded yet.")


def render_security_metrics(security: dict):

    st.subheader("Security Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Blocked Requests",
        security["blocked_requests"],
    )

    col2.metric(
        "Flagged Requests",
        security["flagged_requests"],
    )

    col3.metric(
        "Masked Inputs",
        security["masked_input_requests"],
    )

    col4.metric(
        "Masked Outputs",
        security["masked_output_requests"],
    )

    col5, col6, col7 = st.columns(3)

    col5.metric(
        "Unauthorized Agents",
        security["unauthorized_agent_requests"],
    )

    col6.metric(
        "Input Sensitive Entities",
        security["input_sensitive_entities"],
    )

    col7.metric(
        "Output Sensitive Entities",
        security["output_sensitive_entities"],
    )


def render_usage_metrics(
    usage: dict,
    cost: dict,
):

    st.subheader("Usage and Cost Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Input Tokens",
        f"{usage['total_prompt_tokens']:,}",
    )

    col2.metric(
        "Output Tokens",
        f"{usage['total_completion_tokens']:,}",
    )

    col3.metric(
        "Total Tokens",
        f"{usage['total_tokens']:,}",
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Avg LLM Latency",
        f"{usage['avg_llm_latency_ms'] / 1000:.2f} s",
    )

    col5.metric(
        "Avg Gateway Latency",
        f"{usage['avg_gateway_latency_ms'] / 1000:.2f} s",
    )

    total_cost = float(cost["total_cost"])

    cost_label = "Simulated API Cost" if cost["is_simulated"] else "Local API Cost"

    col6.metric(
        cost_label,
        f"${total_cost:,.6f}",
    )

    if cost["is_simulated"]:
        st.caption(
            "Simulated pricing applies only to recorded "
            "Groq GPT-OSS 20B token usage. "
            "Ollama and unknown models are not priced. "
            "This is not actual provider billing."
        )

    else:
        st.caption(
            "Local pricing mode reports zero estimated API cost. "
            "Hardware and electricity costs are excluded."
        )


def render_daily_trends(trends: list[dict]):

    st.subheader("Daily Gateway Activity")

    if not trends:
        st.info("No gateway activity recorded for the selected period.")

        return

    dataframe = pd.DataFrame(trends)

    dataframe["usage_date"] = pd.to_datetime(dataframe["usage_date"])

    dataframe = dataframe.sort_values("usage_date").set_index("usage_date")

    request_columns = [
        "successful_requests",
        "rejected_requests",
        "failed_requests",
    ]

    request_data = dataframe[request_columns].rename(
        columns={
            "successful_requests": "Successful",
            "rejected_requests": "Rejected",
            "failed_requests": "Failed",
        }
    )

    st.bar_chart(
        request_data,
        stack=True,
    )

    st.subheader("Daily Token Consumption")

    st.line_chart(
        dataframe[["total_tokens"]].rename(columns={"total_tokens": "Total Tokens"})
    )

    st.caption(
        "Dates are based on UTC. Days without recorded activity are not displayed."
    )


def render():

    st.title("Governance Overview")

    st.caption("Centralized visibility into AI agent security, governance and usage.")

    client = APIClient()

    col1, col2 = st.columns([3, 1])

    with col1:
        days = st.selectbox(
            "Trend Period",
            options=[7, 14, 30, 90],
            format_func=lambda value: f"Last {value} days",
        )

    with col2:
        st.button(
            "Refresh Data",
            use_container_width=True,
        )

    st.caption(
        "Summary metrics include all recorded gateway requests. "
        "The selected period applies only to trend charts."
    )

    try:
        with st.spinner("Loading governance metrics..."):
            summary = client.get_monitoring_summary()

            trends = client.get_daily_trends(days=days)

    except APIClientError as error:
        st.error(str(error))

        st.info(
            "Ensure FastAPI and PostgreSQL are running, then refresh the dashboard."
        )

        return

    usage = summary["usage"]
    security = summary["security"]
    cost = summary["cost"]

    render_request_metrics(usage)

    st.divider()

    render_security_metrics(security)

    st.divider()

    render_usage_metrics(
        usage=usage,
        cost=cost,
    )

    st.divider()

    render_daily_trends(trends)
