import streamlit as st


def render():

    st.title("Governance Overview")

    st.caption("Centralized visibility into AI agent security, governance and usage.")

    st.info("Live governance metrics will be integrated in Step 11.2.")

    st.subheader("Platform Capabilities")

    capabilities = [
        (
            "🛡️ Prompt Security",
            "Prompt injection and jailbreak detection.",
        ),
        (
            "🔐 Data Protection",
            "PII and secret detection with masking.",
        ),
        (
            "⚖️ Agent Governance",
            "Agent-level tool and action policy evaluation.",
        ),
        (
            "📋 Audit Logging",
            "Persistent gateway request audit records.",
        ),
        (
            "📊 Usage & Cost",
            "Token consumption and cost estimation.",
        ),
        (
            "🎯 Automated Red Teaming",
            "Predefined security scenario evaluation.",
        ),
    ]

    for index in range(0, len(capabilities), 2):
        columns = st.columns(2)

        for column, capability in zip(
            columns,
            capabilities[index : index + 2],
            strict=True,
        ):
            title, description = capability

            with column:
                with st.container(border=True):
                    st.markdown(f"#### {title}")

                    st.write(description)

                    st.caption("Backend implemented")

    st.divider()

    st.subheader("Development Status")

    col1, col2, col3 = st.columns(3)

    col1.metric("Completed Milestones", "10 / 12")

    col2.metric("Verified Tests", 372)

    col3.metric("Red Team Scenarios", 25)

    st.progress(10 / 12)

    st.caption(
        "Development checkpoint: Milestone 10 completed. "
        "These are static project statistics, "
        "not live monitoring metrics."
    )
