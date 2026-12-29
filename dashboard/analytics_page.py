
import streamlit as st
import pandas as pd
import plotly.express as px

from agents.review_analytics import ReviewAnalytics


def render_analytics_page():

    st.title("Analyst Analytics")

    st.caption(
        "Investigation outcomes, analyst workload "
        "and verification activity."
    )

    analytics = ReviewAnalytics()
    stats = analytics.get_statistics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Investigations",
        stats["total_investigations"]
    )

    col2.metric(
        "Analyst Reviews",
        stats["total_reviews"]
    )

    col3.metric(
        "Open Review Queue",
        stats["open_review_queue"]
    )

    col4.metric(
        "Review Coverage",
        f'{stats["review_coverage"]}%'
    )

    st.progress(
        stats["review_coverage"] / 100
    )

    st.caption(
        "Coverage measures investigations that "
        "received at least one analyst review."
    )

    st.divider()

    status_df = pd.DataFrame({

        "Status": [
            "Pending Review",
            "Confirmed Malicious",
            "Confirmed Benign",
            "Inconclusive",
            "Further Investigation"
        ],

        "Count": [
            stats["pending_review"],
            stats["confirmed_malicious"],
            stats["confirmed_benign"],
            stats["inconclusive"],
            stats["requires_further_investigation"]
        ]
    })

    left, right = st.columns(2)

    with left:

        st.subheader("Verification Outcomes")

        if status_df["Count"].sum() > 0:

            figure = px.pie(
                status_df,
                names="Status",
                values="Count",
                hole=0.55,
                color="Status",
                color_discrete_map={
                    "Pending Review": "#EAB308",
                    "Confirmed Malicious": "#EF4444",
                    "Confirmed Benign": "#22C55E",
                    "Inconclusive": "#3B82F6",
                    "Further Investigation": "#F97316"
                }
            )

            st.plotly_chart(
                figure,
                use_container_width=True
            )

        else:

            st.info("No investigation data available.")

    with right:

        st.subheader("Review Coverage")

        coverage_df = pd.DataFrame({

            "Category": [
                "Reviewed",
                "Unreviewed"
            ],

            "Count": [
                stats["reviewed_investigations"],
                stats["unreviewed_investigations"]
            ]
        })

        figure = px.bar(
            coverage_df,
            x="Category",
            y="Count",
            color="Category",
            text="Count",
            color_discrete_map={
                "Reviewed": "#00BFA5",
                "Unreviewed": "#64748B"
            }
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    st.divider()

    st.subheader("Analyst Activity")

    activity = analytics.get_analyst_activity()

    if activity:

        activity_df = pd.DataFrame(activity)

        st.dataframe(
            activity_df,
            hide_index=True
        )

        figure = px.bar(
            activity_df,
            x="analyst",
            y="total_reviews",
            color_discrete_sequence=["#00BFA5"],
            text="total_reviews"
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    else:

        st.info("No analyst activity recorded.")

    st.divider()

    st.subheader("Review Timeline")

    timeline = analytics.get_review_timeline()

    if timeline:

        timeline_df = pd.DataFrame(timeline)

        figure = px.line(
            timeline_df,
            x="date",
            y="reviews",
            markers=True
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    else:

        st.info("No review timeline available.")

    st.divider()

    st.download_button(
        "Download Verification Statistics",
        data=status_df.to_csv(index=False),
        file_name="verification_statistics.csv",
        mime="text/csv"
    )

    st.caption(
        "Analyst feedback is recorded for oversight. "
        "It does not automatically retrain the ML model."
    )
