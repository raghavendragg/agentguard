from uuid import UUID

import pandas as pd
import streamlit as st

from api_client import APIClient, APIClientError
from config import AGENTS


DISPLAY_COLUMNS = {
    "created_at": "Created At (UTC)",
    "agent_id": "Agent",
    "status": "Status",
    "input_action": "Input Action",
    "output_action": "Output Action",
    "total_tokens": "Tokens",
    "total_latency_ms": "Latency (ms)",
    "http_status": "HTTP Status",
    "error_code": "Error Code",
}


def reset_pagination():

    st.session_state["audit_offset"] = 0

    st.session_state.pop(
        "audit_selected_event",
        None,
    )


def change_page(
    offset: int,
):

    st.session_state["audit_offset"] = max(
        0,
        offset,
    )

    st.session_state.pop(
        "audit_selected_event",
        None,
    )


def render_filters():

    st.subheader("Search and Filter")

    search_mode = st.radio(
        "Search Mode",
        options=[
            "Filter Events",
            "Search by Request ID",
        ],
        horizontal=True,
        key="audit_search_mode",
        on_change=reset_pagination,
    )

    filters = {}

    request_id = None

    if search_mode == "Filter Events":
        col1, col2 = st.columns(2)

        with col1:
            agent_id = st.selectbox(
                "Agent",
                options=["All", *AGENTS],
                key="audit_agent",
                on_change=reset_pagination,
            )

        with col2:
            status = st.selectbox(
                "Status",
                options=[
                    "All",
                    "SUCCESS",
                    "REJECTED",
                    "FAILED",
                ],
                key="audit_status",
                on_change=reset_pagination,
            )

        col3, col4 = st.columns(2)

        with col3:
            input_action = st.selectbox(
                "Input Action",
                options=[
                    "All",
                    "ALLOW",
                    "MASK",
                    "FLAG",
                    "BLOCK",
                ],
                key="audit_input_action",
                on_change=reset_pagination,
            )

        with col4:
            output_action = st.selectbox(
                "Output Action",
                options=[
                    "All",
                    "ALLOW",
                    "MASK",
                ],
                key="audit_output_action",
                on_change=reset_pagination,
            )

        filters = {
            "agent_id": agent_id,
            "status": status,
            "input_action": input_action,
            "output_action": output_action,
        }

        filters = {key: value for key, value in filters.items() if value != "All"}

    else:
        request_id = st.text_input(
            "Request ID",
            placeholder="Enter a gateway request UUID",
            max_chars=36,
            key="audit_request_id",
            on_change=reset_pagination,
        ).strip()

    col5, col6 = st.columns(2)

    with col5:
        limit = st.selectbox(
            "Records Per Page",
            options=[10, 20, 50, 100],
            index=1,
            key="audit_limit",
            on_change=reset_pagination,
        )

    with col6:
        st.button(
            "Refresh Logs",
            use_container_width=True,
            on_click=reset_pagination,
        )

    return (
        search_mode,
        filters,
        request_id,
        limit,
    )


def fetch_events(
    search_mode: str,
    filters: dict,
    request_id: str | None,
    limit: int,
    offset: int,
):

    client = APIClient()

    if search_mode == "Search by Request ID":
        if not request_id:
            st.info("Enter a request ID to retrieve audit events.")

            return None

        try:
            normalized_id = str(UUID(request_id))

        except ValueError:
            st.warning("Please enter a valid request UUID.")

            return None

        return client.get_request_audit_events(
            request_id=normalized_id,
            limit=limit,
            offset=offset,
        )

    return client.get_audit_events(
        **filters,
        limit=limit,
        offset=offset,
    )


def render_page_metrics(
    result: dict,
):

    items = result["items"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Matching Events",
        result.get("total", "N/A"),
    )

    col2.metric(
        "Successful (Page)",
        sum(item["status"] == "SUCCESS" for item in items),
    )

    col3.metric(
        "Rejected (Page)",
        sum(item["status"] == "REJECTED" for item in items),
    )

    col4.metric(
        "Failed (Page)",
        sum(item["status"] == "FAILED" for item in items),
    )

    st.caption(
        "Status counts represent the current page, not all matching audit events."
    )


def render_audit_table(
    items: list[dict],
):

    st.subheader("Audit Events")

    if not items:
        st.info("No audit records found on this page.")

        return

    dataframe = pd.DataFrame(items)

    dataframe["created_at"] = pd.to_datetime(
        dataframe["created_at"],
        utc=True,
    ).dt.strftime("%Y-%m-%d %H:%M:%S")

    display_data = dataframe[list(DISPLAY_COLUMNS)].rename(columns=DISPLAY_COLUMNS)

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
    )

    st.caption("Timestamps are displayed in UTC.")


def render_pagination(
    result: dict,
):

    limit = result["limit"]

    offset = result["offset"]

    items = result["items"]

    total = result.get("total")

    start = offset + 1 if items else 0

    end = offset + len(items) if items else 0

    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        st.button(
            "Previous",
            disabled=offset == 0,
            use_container_width=True,
            on_click=change_page,
            args=(offset - limit,),
        )

    with col2:
        if total is not None:
            st.caption(f"Showing {start}–{end} of {total} events")

        else:
            st.caption(f"Showing {start}–{end} events")

    with col3:
        st.button(
            "Next",
            disabled=not result["has_more"],
            use_container_width=True,
            on_click=change_page,
            args=(offset + limit,),
        )


def render_event_details(
    items: list[dict],
):

    if not items:
        return

    st.divider()

    st.subheader("Inspect Audit Event")

    events = {item["event_id"]: item for item in items}

    def format_event(event_id):

        event = events[event_id]

        return (
            f"{event['status']} | "
            f"{event['agent_id'] or 'Unknown agent'} | "
            f"{event['created_at']} | "
            f"{event_id[:8]}"
        )

    selected_id = st.selectbox(
        "Select Event",
        options=list(events),
        format_func=format_event,
        key="audit_selected_event",
    )

    event = events[selected_id]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Status",
        event["status"],
    )

    col2.metric(
        "Input Decision",
        event["input_action"] or "N/A",
    )

    col3.metric(
        "HTTP Status",
        event["http_status"],
    )

    st.markdown("**Request ID**")

    st.code(
        event["request_id"],
        language="text",
    )

    st.markdown("**Event ID**")

    st.code(
        event["event_id"],
        language="text",
    )

    with st.expander(
        "Complete Audit Metadata",
        expanded=True,
    ):
        st.json(event)

    st.caption(
        "Audit records contain operational metadata only. "
        "Raw prompts and LLM responses are not stored "
        "in the audit table."
    )


def render():

    st.title("Audit Logs")

    st.caption("Inspect persistent gateway activity and security decisions.")

    st.info(
        "Read-only audit records. "
        "Prompt scans and standalone policy evaluations "
        "are not gateway chat audit events."
    )

    if "audit_offset" not in st.session_state:
        st.session_state["audit_offset"] = 0

    (
        search_mode,
        filters,
        request_id,
        limit,
    ) = render_filters()

    offset = st.session_state["audit_offset"]

    try:
        with st.spinner("Loading audit records..."):
            result = fetch_events(
                search_mode=search_mode,
                filters=filters,
                request_id=request_id,
                limit=limit,
                offset=offset,
            )

    except APIClientError as error:
        st.error(str(error))

        st.info("Ensure FastAPI and PostgreSQL are running.")

        return

    if result is None:
        return

    st.divider()

    render_page_metrics(result)

    render_audit_table(result["items"])

    render_pagination(result)

    render_event_details(result["items"])
