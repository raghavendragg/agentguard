import pandas as pd
import streamlit as st
from api_client import APIClient, APIClientError


def format_number(value):
    return f"{int(value or 0):,}"


def format_cost(value):
    return f"${float(value or 0):,.6f}"


def format_latency(value):
    return f"{float(value or 0) / 1000:.2f} s"


def render_pricing_information(cost: dict):
    st.subheader("Pricing Configuration")

    is_simulated = cost["is_simulated"]

    if is_simulated:
        st.warning(
            "Simulated pricing applies only to Groq GPT-OSS 20B. "
            "Ollama and unknown models are not priced. "
            "Displayed costs are hypothetical estimates "
            "and do not represent actual provider bills."
        )

    else:
        st.info(
            "Local pricing mode. "
            "Estimated external API costs are set to zero. "
            "Hardware and electricity costs are excluded."
        )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Pricing Mode",
        cost["pricing_mode"].title(),
    )

    col2.metric(
        "Input Price / 1M Tokens",
        format_cost(cost["input_price_per_million"]),
    )

    col3.metric(
        "Output Price / 1M Tokens",
        format_cost(cost["output_price_per_million"]),
    )

    if is_simulated:
        st.caption("Priced model: groq/openai/gpt-oss-20b")

        col4, col5 = st.columns(2)

        col4.metric(
            "Priced Input Tokens",
            format_number(cost["prompt_tokens"]),
        )

        col5.metric(
            "Priced Output Tokens",
            format_number(cost["completion_tokens"]),
        )


def render_summary(usage: dict, cost: dict):
    st.subheader("Overall Usage")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Requests",
        format_number(usage["total_requests"]),
    )

    col2.metric(
        "Successful",
        format_number(usage["successful_requests"]),
    )

    col3.metric(
        "Rejected",
        format_number(usage["rejected_requests"]),
    )

    col4.metric(
        "Failed",
        format_number(usage["failed_requests"]),
    )

    st.subheader("Token Consumption")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Input Tokens",
        format_number(usage["total_prompt_tokens"]),
    )

    col2.metric(
        "Output Tokens",
        format_number(usage["total_completion_tokens"]),
    )

    col3.metric(
        "Total Tokens",
        format_number(usage["total_tokens"]),
    )

    st.caption(
        f"Requests with token usage metadata: "
        f"{format_number(usage['requests_with_token_usage'])}"
    )

    st.subheader("Performance")

    col1, col2 = st.columns(2)

    col1.metric(
        "Average LLM Latency",
        format_latency(usage["avg_llm_latency_ms"]),
    )

    col2.metric(
        "Average Gateway Latency",
        format_latency(usage["avg_gateway_latency_ms"]),
    )

    st.subheader("API Cost Breakdown")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Input Cost",
        format_cost(cost["input_cost"]),
    )

    col2.metric(
        "Output Cost",
        format_cost(cost["output_cost"]),
    )

    col3.metric(
        "Simulated Total Cost" if cost["is_simulated"] else "Local Cost Estimate",
        format_cost(cost["total_cost"]),
    )


def prepare_usage_dataframe(
    records: list[dict],
):
    rows = []

    for record in records:
        row = {key: value for key, value in record.items() if key != "cost"}

        row["total_cost_usd"] = float(record["cost"]["total_cost"])

        row["pricing_mode"] = record["cost"]["pricing_mode"]

        row["cost_input_tokens"] = record["cost"]["prompt_tokens"]

        row["cost_output_tokens"] = record["cost"]["completion_tokens"]

        rows.append(row)

    return pd.DataFrame(rows)


def render_usage_table(
    dataframe: pd.DataFrame,
    columns: dict,
    filename: str,
    download_key: str,
):
    display_data = dataframe[list(columns)].rename(columns=columns)

    st.dataframe(
        display_data,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Cost (USD)": st.column_config.NumberColumn(format="$%.6f"),
            "Avg. LLM Latency (ms)": (st.column_config.NumberColumn(format="%.2f")),
        },
    )

    st.download_button(
        label="Download CSV",
        data=dataframe.to_csv(index=False),
        file_name=filename,
        mime="text/csv",
        key=download_key,
    )


def render_agent_usage(records: list[dict]):
    st.subheader("Agent-Level Usage")

    if not records:
        st.info("No agent usage records available.")
        return

    dataframe = prepare_usage_dataframe(records)

    dataframe = dataframe.sort_values(
        "total_tokens",
        ascending=False,
    )

    chart_data = dataframe.set_index("agent_id")[
        ["prompt_tokens", "completion_tokens"]
    ].rename(
        columns={
            "prompt_tokens": "Input Tokens",
            "completion_tokens": "Output Tokens",
        }
    )

    st.markdown("**Token Consumption by Agent**")

    st.bar_chart(
        chart_data,
        stack=True,
    )

    st.markdown("**Request Distribution by Agent**")

    request_data = dataframe.set_index("agent_id")[
        [
            "successful_requests",
            "rejected_requests",
            "failed_requests",
        ]
    ].rename(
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

    columns = {
        "agent_id": "Agent",
        "total_requests": "Requests",
        "successful_requests": "Successful",
        "rejected_requests": "Rejected",
        "failed_requests": "Failed",
        "prompt_tokens": "Input Tokens",
        "completion_tokens": "Output Tokens",
        "total_tokens": "Total Tokens",
        "avg_llm_latency_ms": "Avg. LLM Latency (ms)",
        "total_cost_usd": "Cost (USD)",
    }

    render_usage_table(
        dataframe=dataframe,
        columns=columns,
        filename="agent_usage.csv",
        download_key="download_agent_usage",
    )

    st.caption(
        "Records without an assigned agent are included "
        "in overall usage but excluded from agent-level "
        "aggregation."
    )


def render_model_usage(records: list[dict]):
    st.subheader("Model-Level Usage")

    if not records:
        st.info("No model usage records available.")
        return

    dataframe = prepare_usage_dataframe(records)

    dataframe = dataframe.sort_values(
        "total_tokens",
        ascending=False,
    )

    chart_data = dataframe.set_index("model")[
        ["prompt_tokens", "completion_tokens"]
    ].rename(
        columns={
            "prompt_tokens": "Input Tokens",
            "completion_tokens": "Output Tokens",
        }
    )

    st.markdown("**Token Consumption by Model**")

    st.bar_chart(
        chart_data,
        stack=True,
    )

    columns = {
        "model": "Model",
        "total_requests": "Requests",
        "successful_requests": "Successful",
        "failed_requests": "Failed",
        "prompt_tokens": "Input Tokens",
        "completion_tokens": "Output Tokens",
        "total_tokens": "Total Tokens",
        "avg_llm_latency_ms": "Avg. LLM Latency (ms)",
        "total_cost_usd": "Cost (USD)",
    }

    render_usage_table(
        dataframe=dataframe,
        columns=columns,
        filename="model_usage.csv",
        download_key="download_model_usage",
    )

    st.caption(
        "Model-level records represent requests "
        "with model metadata, including recorded "
        "failed attempts."
    )


def render_daily_trends(records: list[dict]):
    st.subheader("Daily Usage Trends")

    if not records:
        st.info("No usage records for the selected period.")
        return

    dataframe = pd.DataFrame(records)

    dataframe["usage_date"] = pd.to_datetime(dataframe["usage_date"])

    dataframe = dataframe.sort_values("usage_date").set_index("usage_date")

    st.markdown("**Daily Request Volume**")

    request_data = dataframe[
        [
            "successful_requests",
            "rejected_requests",
            "failed_requests",
        ]
    ].rename(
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

    st.markdown("**Daily Token Consumption**")

    st.line_chart(
        dataframe[["total_tokens"]].rename(columns={"total_tokens": "Total Tokens"})
    )

    st.dataframe(
        dataframe.reset_index(),
        hide_index=True,
        use_container_width=True,
    )

    st.caption(
        "Daily aggregation uses UTC calendar dates. "
        "Dates without recorded activity are omitted."
    )


def render():
    st.title("Usage & Cost")

    st.caption("Monitor LLM consumption, performance and estimated API costs.")

    col1, col2 = st.columns([3, 1])

    with col1:
        days = st.selectbox(
            "Trend Period",
            options=[7, 14, 30, 90],
            format_func=lambda value: f"Last {value} days",
            key="usage_trend_period",
        )

    with col2:
        st.button(
            "Refresh Data",
            use_container_width=True,
            key="refresh_usage_data",
        )

    st.caption(
        "Summary, agent and model metrics include "
        "all recorded activity. The selected period "
        "applies only to daily trends."
    )

    client = APIClient()

    try:
        with st.spinner("Loading usage and cost metrics..."):
            summary = client.get_monitoring_summary()

            agent_usage = client.get_agent_usage()

            model_usage = client.get_model_usage()

            daily_trends = client.get_daily_trends(days=days)

    except APIClientError as error:
        st.error(str(error))

        st.info("Ensure FastAPI and PostgreSQL are running.")

        return

    usage = summary["usage"]
    cost = summary["cost"]

    render_pricing_information(cost)

    st.divider()

    render_summary(
        usage=usage,
        cost=cost,
    )

    st.divider()

    agent_tab, model_tab, trend_tab = st.tabs(
        [
            "Agent Usage",
            "Model Usage",
            "Daily Trends",
        ]
    )

    with agent_tab:
        render_agent_usage(agent_usage)

    with model_tab:
        render_model_usage(model_usage)

    with trend_tab:
        render_daily_trends(daily_trends)
