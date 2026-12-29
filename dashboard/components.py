from dashboard.risk_visualization import render_risk_assessments
import json
from reports.pdf_generator import generate_pdf_report
import streamlit as st
import pandas as pd


def render_report(result):

    report = result["report"]
    investigation = result["investigation"]

    st.divider()

    st.subheader(
        f"Investigation #{result['investigation_id']}"
    )

    status = report["investigation_status"]

    if status == "COMPLETED":
        st.success("Investigation completed")

    elif status == "PARTIAL_SUCCESS":
        st.warning("Investigation partially completed")

    elif status == "NO_TARGETS":
        st.info("No supported investigation targets found")

    else:
        st.error("Investigation failed")

    summary = report["execution_summary"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Indicators",
        report["indicators"]["total_indicators"]
    )

    col2.metric(
        "Successful Tools",
        summary["successful_steps"]
    )

    col3.metric(
        "Failed Tools",
        summary["failed_steps"]
    )

    col4.metric(
        "Execution Time",
        f"{summary['execution_time_seconds']}s"
    )

    st.caption(
        f"Planning: {report['planning_method']} | "
        f"Reporting: {report['report_generation_method']}"
    )

    
    verification_status = report.get(
        "verification_status",
        "PENDING_ANALYST_REVIEW"
    )

    status_label = verification_status.replace("_", " ")

    if verification_status == "CONFIRMED_BENIGN":

        st.success(f"Analyst decision: {status_label}")

    elif verification_status == "CONFIRMED_MALICIOUS":

        st.error(f"Analyst decision: {status_label}")

    elif verification_status == "INCONCLUSIVE":

        st.info(f"Analyst decision: {status_label}")

    else:

        st.warning(f"Verification status: {status_label}")

    if report.get("analyst_review"):

        review = report["analyst_review"]

        with st.expander("Analyst Review Details"):

            st.write("Analyst:", review["analyst"])
            st.write("Decision:", review["decision"])
            st.write("Reviewed at:", review["reviewed_at"])
            st.text(review["notes"])

    render_risk_assessments(report)
    tabs = st.tabs([
        "Key Findings",
        "Extracted IOCs",
        "Investigation Plan",
        "Technical Evidence",
        "Recommendations",
        "Raw Data"
    ])

    with tabs[0]:

        findings = report["key_findings"]

        if not findings:
            st.info("No key findings available.")

        for finding in findings:

            with st.container(border=True):

                st.markdown(
                    f"**{finding['evidence_id']} — "
                    f"{finding['source']}**"
                )

                st.code(
                    finding["target"],
                    language=None
                )

                st.text(finding["finding"])

    with tabs[1]:

        rows = []

        for category, values in (
            report["indicators"].items()
        ):

            if isinstance(values, list):

                for value in values:

                    rows.append({
                        "Indicator Type": category,
                        "Indicator": value
                    })

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True
            )

        else:

            st.info("No indicators extracted.")

    with tabs[2]:

        steps = investigation["planned_steps"]

        if steps:

            st.dataframe(
                pd.DataFrame(steps),
                hide_index=True
            )

        else:

            st.info("No investigation steps planned.")

        rejected = investigation["rejected_steps"]

        if rejected:

            st.subheader("Rejected AI decisions")

            for item in rejected:
                st.text(str(item))

    with tabs[3]:

        evidence = report["complete_evidence"]

        if not evidence:
            st.info("No technical evidence collected.")

        for item in evidence:

            with st.expander(
                f"{item['evidence_id']} — "
                f"{item['source']}"
            ):

                st.code(
                    item["target"],
                    language=None
                )

                st.text(item["finding"])

    with tabs[4]:

        st.subheader("Recommended analyst actions")

        for action in report["recommended_actions"]:

            st.markdown(f"- {action}")

        st.subheader("Investigation limitations")

        for limitation in report["limitations"]:

            st.markdown(f"- {limitation}")

    with tabs[5]:

        st.json(investigation)

    st.download_button(
        label="Download Investigation Report",
        data=json.dumps(
            report,
            indent=4,
            ensure_ascii=False
        ),
        file_name=(
            f"investigation_"
            f"{result['investigation_id']}.json"
        ),
        mime="application/json"
    )
