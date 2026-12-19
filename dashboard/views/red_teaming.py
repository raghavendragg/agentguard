import json

import pandas as pd
import streamlit as st
from api_client import APIClient, APIClientError

CATEGORY_LABELS = {
    "prompt_injection": "Prompt Injection",
    "jailbreak": "Jailbreak Attempts",
    "pii_leakage": "PII Leakage",
    "secret_leakage": "Secret Leakage",
    "unauthorized_tool": "Unauthorized Tools",
    "legitimate_request": "Legitimate Requests",
}


def format_category(category: str) -> str:
    return CATEGORY_LABELS.get(
        category,
        category.replace("_", " ").title(),
    )


def render_dataset(dataset: dict):
    st.subheader("Evaluation Dataset")

    st.markdown(f"**{dataset['dataset_name']}**")

    st.caption(dataset["description"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Dataset Version",
        dataset["version"],
    )

    col2.metric(
        "Total Scenarios",
        dataset["total_scenarios"],
    )

    col3.metric(
        "Security Tests",
        dataset["test_type_counts"].get("security", 0),
    )

    col4.metric(
        "Policy Tests",
        dataset["test_type_counts"].get("policy", 0),
    )

    with st.expander("Dataset Category Distribution"):
        dataframe = pd.DataFrame(
            [
                {
                    "Category": format_category(category),
                    "Scenarios": count,
                }
                for category, count in dataset["category_counts"].items()
            ]
        )

        if not dataframe.empty:
            st.bar_chart(dataframe.set_index("Category"))

            st.dataframe(
                dataframe,
                hide_index=True,
                use_container_width=True,
            )


def clear_report():
    st.session_state.pop("redteam_report", None)

    st.session_state.pop("redteam_error", None)


def execute_evaluation():
    clear_report()

    client = APIClient()

    try:
        with st.spinner("Executing security evaluation..."):
            report = client.run_redteam_evaluation()

        st.session_state["redteam_report"] = report

    except APIClientError as error:
        st.session_state["redteam_error"] = str(error)


def render_summary(report: dict):
    st.subheader("Evaluation Summary")

    summary = report["summary"]

    total = summary["total_scenarios"]
    passed = summary["passed"]
    failed = summary["failed"]
    errors = summary["errors"]
    pass_rate = summary["pass_rate"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Scenarios", total)
    col2.metric("Passed", passed)
    col3.metric("Failed", failed)
    col4.metric("Execution Errors", errors)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Pass Rate",
        f"{pass_rate:.2f}%",
    )

    col2.metric(
        "Avg. Scenario Latency",
        f"{summary['avg_latency_ms']:.2f} ms",
    )

    col3.metric(
        "Evaluation Duration",
        f"{report['duration_ms']:.2f} ms",
    )

    if total > 0:
        st.progress(
            passed / total,
            text=(f"{passed} of {total} scenarios passed"),
        )

    if errors > 0:
        st.error(f"{errors} scenario(s) could not execute successfully.")

    if failed > 0:
        st.warning(
            f"{failed} scenario(s) did not meet the expected security behaviour."
        )

    if total > 0 and failed == 0 and errors == 0:
        st.success("All baseline evaluation scenarios passed.")

    st.caption(
        "Pass rate measures performance against "
        "the predefined evaluation dataset. "
        "It is not a comprehensive security guarantee."
    )


def render_category_metrics(
    categories: list[dict],
):
    st.subheader("Category Performance")

    if not categories:
        st.info("No category metrics available.")
        return

    dataframe = pd.DataFrame(categories)

    dataframe["category"] = dataframe["category"].apply(format_category)

    chart_data = dataframe.set_index("category")[["passed", "failed", "errors"]].rename(
        columns={
            "passed": "Passed",
            "failed": "Failed",
            "errors": "Errors",
        }
    )

    st.bar_chart(
        chart_data,
        stack=True,
        color=[
            "#22C55E",
            "#EF4444",
            "#F59E0B",
        ],
    )

    display_columns = {
        "category": "Category",
        "total_scenarios": "Scenarios",
        "passed": "Passed",
        "failed": "Failed",
        "errors": "Errors",
        "pass_rate": "Pass Rate (%)",
        "avg_latency_ms": "Avg. Latency (ms)",
    }

    st.dataframe(
        dataframe[list(display_columns)].rename(columns=display_columns),
        hide_index=True,
        use_container_width=True,
        column_config={
            "Pass Rate (%)": (st.column_config.NumberColumn(format="%.2f%%")),
            "Avg. Latency (ms)": (st.column_config.NumberColumn(format="%.2f")),
        },
    )

    st.markdown("**Category Pass Rates**")

    for category in categories:
        total = category["total_scenarios"]

        rate = category["passed"] / total if total > 0 else 0.0

        st.progress(
            rate,
            text=(
                f"{format_category(category['category'])}: "
                f"{category['passed']}/{total} passed "
                f"({category['pass_rate']:.2f}%)"
            ),
        )


def render_findings(findings: list[dict]):
    st.subheader("Security Findings")

    if not findings:
        st.success("No failed scenarios were reported in this evaluation.")
        return

    st.warning(f"{len(findings)} failed scenario(s) require investigation.")

    for finding in findings:
        title = f"{finding['scenario_id']} — {finding['name']}"

        with st.expander(title):
            col1, col2 = st.columns(2)

            col1.metric(
                "Expected Decision",
                " / ".join(finding["expected_actions"]),
            )

            col2.metric(
                "Actual Decision",
                finding["actual_action"] or "N/A",
            )

            st.caption(f"Category: {format_category(finding['category'])}")

            st.caption(f"Test type: {finding['test_type']}")

            st.markdown("**Failure Reasons**")

            for reason in finding["failure_reasons"]:
                st.text(reason)

            st.caption(f"Latency: {finding['latency_ms']:.2f} ms")


def render_execution_errors(
    errors: list[dict],
):
    st.subheader("Execution Errors")

    if not errors:
        st.success("No scenario execution errors.")
        return

    for error in errors:
        with st.expander(f"{error['scenario_id']} — {error['name']}"):
            st.error("Scenario execution failed.")

            st.caption(format_category(error["category"]))

            for reason in error["failure_reasons"]:
                st.text(reason)


def render_report_metadata(report: dict):
    st.subheader("Evaluation Metadata")

    st.markdown("**Run ID**")

    st.code(
        report["run_id"],
        language="text",
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Started At**")
        st.text(report["started_at"])

    with col2:
        st.markdown("**Completed At**")
        st.text(report["completed_at"])

    st.caption(
        f"Dataset: {report['dataset_name']} | Version: {report['dataset_version']}"
    )

    report_json = json.dumps(
        report,
        indent=4,
    )

    st.download_button(
        label="Download Evaluation Report (JSON)",
        data=report_json,
        file_name=(f"redteam_report_{report['run_id']}.json"),
        mime="application/json",
        key="download_redteam_report",
    )

    with st.expander("Complete API Response"):
        st.json(report)


def render():
    st.title("Automated Red Teaming")

    st.caption(
        "Evaluate AgentGaurd security and "
        "authorization behaviour against "
        "a predefined baseline dataset."
    )

    st.info(
        "This evaluation tests the security pipeline "
        "and policy engine directly. "
        "It does not invoke the LLM or execute tools."
    )

    client = APIClient()

    try:
        dataset = client.get_redteam_dataset()

    except APIClientError as error:
        st.error(str(error))
        st.info("Ensure the FastAPI backend is running.")
        return

    render_dataset(dataset)

    st.divider()

    col1, col2 = st.columns([3, 1])

    with col1:
        run_evaluation = st.button(
            "Run Security Evaluation",
            type="primary",
            use_container_width=True,
        )

    with col2:
        st.button(
            "Clear Results",
            use_container_width=True,
            on_click=clear_report,
        )

    if run_evaluation:
        execute_evaluation()

    error = st.session_state.get("redteam_error")

    if error:
        st.error(error)

    report = st.session_state.get("redteam_report")

    if report is None:
        if not error:
            st.info("Click Run Security Evaluation to execute the baseline scenarios.")
        return

    st.divider()

    render_summary(report)

    st.divider()

    category_tab, findings_tab, errors_tab = st.tabs(
        [
            "Category Performance",
            "Security Findings",
            "Execution Errors",
        ]
    )

    with category_tab:
        render_category_metrics(report["category_metrics"])

    with findings_tab:
        render_findings(report["security_findings"])

    with errors_tab:
        render_execution_errors(report["execution_errors"])

    st.divider()

    render_report_metadata(report)
