import httpx
import streamlit as st

from config import (
    API_BASE_URL,
    API_TIMEOUT,
    APP_DESCRIPTION,
    APP_NAME,
    APP_VERSION,
)
from views import (
    agent_policies,
    overview,
    security_playground,
)


st.set_page_config(
    page_title=APP_NAME,
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


PAGES = [
    "Overview",
    "Security Playground",
    "Agent Policies",
    "Audit Logs",
    "Usage & Cost",
    "Red Teaming",
]


PAGE_DESCRIPTIONS = {
    "Security Playground": (
        "Scan prompts and interact with the protected LLM gateway."
    ),
    "Agent Policies": ("Evaluate agent-level tool and action permissions."),
    "Audit Logs": ("Search and filter gateway audit records."),
    "Usage & Cost": ("Monitor token consumption, latency and estimated API costs."),
    "Red Teaming": (
        "Execute automated security evaluations and review security findings."
    ),
}


@st.cache_data(ttl=10, show_spinner=False)
def check_backend_health() -> bool:
    """Check FastAPI endpoint availability."""

    try:
        response = httpx.get(
            f"{API_BASE_URL}/health",
            timeout=min(API_TIMEOUT, 5.0),
        )

        return response.status_code == 200

    except httpx.HTTPError:
        return False


def render_sidebar():

    with st.sidebar:
        st.title(f"🛡️ {APP_NAME}")

        st.caption(APP_DESCRIPTION)

        st.caption(f"Version: {APP_VERSION}")

        st.divider()

        st.markdown("### Workspace")

        selected_page = st.radio(
            "Navigation",
            PAGES,
            label_visibility="collapsed",
        )

        st.divider()

        st.markdown("### System Status")

        backend_online = check_backend_health()

        if backend_online:
            st.success("FastAPI Connected")

        else:
            st.error("FastAPI Unavailable")

        st.caption(API_BASE_URL)

        if st.button(
            "Refresh Status",
            use_container_width=True,
        ):
            check_backend_health.clear()

            st.rerun()

        st.divider()

        st.caption("Local POC Environment")

        st.caption("AI Security • Governance • Observability")

    return selected_page


def render_placeholder(page: str):

    st.title(page)

    st.caption(PAGE_DESCRIPTIONS.get(page, ""))

    st.info("This dashboard module will be implemented in an upcoming step.")


def main():

    selected_page = render_sidebar()

    if selected_page == "Overview":
        overview.render()

    elif selected_page == "Security Playground":
        security_playground.render()

    elif selected_page == "Agent Policies":
        agent_policies.render()

    else:
        render_placeholder(selected_page)


if __name__ == "__main__":
    main()
