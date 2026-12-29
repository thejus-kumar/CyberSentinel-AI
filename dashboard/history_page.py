
import streamlit as st
import pandas as pd

from agents.memory import AgentMemory
from dashboard.components import render_report


def render_history_page():

    st.title("Investigation History")

    st.caption(
        "Search, filter and retrieve saved investigations."
    )

    memory = AgentMemory()

    history = memory.list_investigations(
        limit=1000
    )

    if not history:

        st.info("No saved investigations available.")
        return

    df = pd.DataFrame(history)

    st.metric(
        "Investigation Records Loaded",
        len(df)
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:

        search = st.text_input(
            "Search investigations",
            placeholder="ID, domain, URL or keyword"
        )

    with col2:

        status_filter = st.selectbox(
            "Investigation Status",
            [
                "ALL",
                "COMPLETED",
                "PARTIAL_SUCCESS",
                "FAILED",
                "NO_TARGETS"
            ]
        )

    with col3:

        review_filter = st.selectbox(
            "Verification Status",
            [
                "ALL",
                "PENDING_ANALYST_REVIEW",
                "CONFIRMED_MALICIOUS",
                "CONFIRMED_BENIGN",
                "INCONCLUSIVE",
                "REQUIRES_FURTHER_INVESTIGATION"
            ]
        )

    filtered = df.copy()

    if status_filter != "ALL":

        filtered = filtered[
            filtered["investigation_status"]
            == status_filter
        ]

    if review_filter != "ALL":

        filtered = filtered[
            filtered["verification_status"]
            == review_filter
        ]

    if search.strip():

        query = search.strip().casefold()

        matching_ids = []

        for investigation_id in filtered["id"]:

            record = memory.get_investigation(
                int(investigation_id)
            )

            if record is None:
                continue

            searchable_text = " ".join([
                str(investigation_id),
                str(record.get("complaint", "")),
                str(
                    record.get("report", {})
                    .get("indicators", {})
                )
            ]).casefold()

            if query in searchable_text:

                matching_ids.append(
                    investigation_id
                )

        filtered = filtered[
            filtered["id"].isin(matching_ids)
        ]

    st.caption(
        f"Showing {len(filtered)} "
        f"of {len(df)} loaded investigations"
    )

    if filtered.empty:

        st.warning(
            "No investigations match your filters."
        )

        return

    st.dataframe(
        filtered,
        hide_index=True
    )

    st.divider()

    st.subheader("Retrieve Investigation")

    selected_id = st.selectbox(
        "Select investigation",
        filtered["id"].tolist(),
        format_func=lambda value: (
            f"Investigation #{value}"
        )
    )

    record = memory.get_investigation(
        int(selected_id)
    )

    if record is None:

        st.error("Investigation not found.")
        return

    st.subheader("Original Complaint")

    st.text(record.get("complaint", ""))

    st.caption(
        "Retrieved from local database. "
        "No investigation tools have been rerun."
    )

    render_report({
        "investigation_id": record["id"],
        "investigation": record["investigation"],
        "report": record["report"]
    })
