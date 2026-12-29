
import streamlit as st
import pandas as pd

from agents.memory import AgentMemory
from agents.verification import AnalystVerification
from dashboard.components import render_report


def render_review_page():

    st.title("Human Analyst Verification")

    st.caption(
        "Review investigation evidence and "
        "record analyst decisions."
    )

    memory = AgentMemory()

    verification = AnalystVerification(memory)

    pending = verification.list_pending_reviews()

    st.metric(
        "Investigations Awaiting Review",
        len(pending)
    )

    if pending:

        st.dataframe(
            pd.DataFrame(pending),
            hide_index=True
        )

    history = memory.list_investigations(
        limit=100
    )

    if not history:

        st.info("No investigations available.")

        return

    record_ids = [
        record["id"]
        for record in history
    ]

    investigation_id = st.selectbox(
        "Select investigation",
        record_ids,
        format_func=lambda value: (
            f"Investigation #{value}"
        )
    )

    record = memory.get_investigation(
        investigation_id
    )

    if record is None:

        st.error("Investigation not found.")

        return

    st.subheader("Original Complaint")

    st.text(record["complaint"])

    with st.expander(
        "Review Complete Investigation",
        expanded=True
    ):

        render_report({
            "investigation_id": record["id"],
            "investigation": record["investigation"],
            "report": record["report"]
        })

    st.divider()

    st.subheader("Submit Analyst Decision")

    st.caption(
        f"Current verification status: "
        f"{record['verification_status']}"
    )

    with st.form("analyst_review_form"):

        analyst = st.text_input(
            "Analyst Name",
            max_chars=100
        )

        decision = st.selectbox(
            "Verification Decision",
            [
                "INCONCLUSIVE",
                "REQUIRES_FURTHER_INVESTIGATION",
                "CONFIRMED_BENIGN",
                "CONFIRMED_MALICIOUS"
            ]
        )

        notes = st.text_area(
            "Review Justification",
            height=150,
            max_chars=5000
        )

        confirmed = st.checkbox(
            "I have manually reviewed the "
            "available evidence."
        )

        submitted = st.form_submit_button(
            "Submit Analyst Review",
            type="primary"
        )

    if submitted:

        if not confirmed:

            st.warning(
                "Please confirm that you "
                "reviewed the evidence."
            )

        else:

            try:

                review_id = verification.submit_review(
                    investigation_id,
                    decision,
                    analyst,
                    notes
                )

                st.session_state[
                    "review_message"
                ] = f"Review #{review_id} saved."

                st.session_state.pop(
                    "complaint_result", None
                )

                st.session_state.pop(
                    "url_result", None
                )

                st.rerun()

            except Exception as error:

                st.error(str(error))

    message = st.session_state.pop(
        "review_message",
        None
    )

    if message:

        st.success(message)

    st.divider()

    st.subheader("Analyst Review Audit Trail")

    reviews = verification.get_review_history(
        investigation_id
    )

    if reviews:

        st.dataframe(
            pd.DataFrame(reviews),
            hide_index=True
        )

    else:

        st.info(
            "No previous analyst reviews."
        )
