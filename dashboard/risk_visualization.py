
import streamlit as st
import plotly.graph_objects as go
import pandas as pd


RISK_COLORS = {
    "LOW": "#22C55E",
    "MEDIUM": "#EAB308",
    "HIGH": "#F97316",
    "CRITICAL": "#EF4444",
    "INSUFFICIENT_EVIDENCE": "#64748B"
}


def render_risk_assessments(report):

    st.subheader("Investigation Risk Assessment")

    assessments = report.get("risk_assessments", [])

    if not assessments:

        st.info(
            "No combined risk assessment available "
            "for this investigation."
        )

        return

    for assessment in assessments:

        with st.container(border=True):

            st.code(
                assessment["target"],
                language=None
            )

            score = assessment["final_risk_score"]

            priority = assessment[
                "investigation_priority"
            ]

            coverage = assessment[
                "coverage_percentage"
            ]

            left, right = st.columns(2)

            with left:

                if score is None:

                    st.warning(
                        "Insufficient scoring evidence"
                    )

                else:

                    figure = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=score,
                        number={"suffix": "/100"},
                        title={
                            "text": "Combined Risk Score"
                        },
                        gauge={
                            "axis": {
                                "range": [0, 100]
                            },

                            "bar": {
                                "color": RISK_COLORS.get(
                                    priority,
                                    "#64748B"
                                )
                            },

                            "steps": [
                                {
                                    "range": [0, 25],
                                    "color": "#164B35"
                                },
                                {
                                    "range": [25, 50],
                                    "color": "#5B4815"
                                },
                                {
                                    "range": [50, 80],
                                    "color": "#663816"
                                },
                                {
                                    "range": [80, 100],
                                    "color": "#641E28"
                                }
                            ]
                        }
                    ))

                    figure.update_layout(
                        height=280,
                        paper_bgcolor="rgba(0,0,0,0)",
                        font={"color": "#E6EDF7"},
                        margin={
                            "l": 30,
                            "r": 30,
                            "t": 60,
                            "b": 20
                        }
                    )

                    st.plotly_chart(figure)

            with right:

                st.metric(
                    "Investigation Priority",
                    priority.replace("_", " ")
                )

                st.metric(
                    "Evidence Coverage",
                    f"{coverage}%"
                )

                st.progress(coverage / 100)

                for source, available in (
                    assessment["evidence_coverage"].items()
                ):

                    label = (
                        source.replace("_", " ").title()
                    )

                    if available:
                        st.success(label)

                    else:
                        st.caption(
                            f"{label}: unavailable"
                        )

            evidence = assessment.get("evidence", [])

            if evidence:

                st.markdown("**Score contributions**")

                st.dataframe(
                    pd.DataFrame(evidence),
                    hide_index=True
                )

            with st.expander("Risk assessment limitations"):

                for limitation in assessment[
                    "limitations"
                ]:

                    st.text(limitation)

            st.caption(
                "Experimental heuristic score. "
                "Not a calibrated probability or "
                "verified security verdict."
            )
