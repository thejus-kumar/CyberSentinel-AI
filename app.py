from dashboard.explainability_page import render_explainability_page
from dashboard.analytics_page import render_analytics_page
from agents.review_analytics import ReviewAnalytics
from dashboard.styles import apply_dashboard_styles
from dashboard.history_page import render_history_page
from dashboard.review_page import render_review_page
from dashboard.investigation_service import InvestigationService
from dashboard.components import render_report
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

from agents.memory import AgentMemory


st.set_page_config(
    page_title="CyberSentinel AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)
apply_dashboard_styles()

memory = AgentMemory()
@st.cache_resource
def get_investigation_service():
    return InvestigationService()

def check_ollama():

    try:

        response = requests.get(
            "http://127.0.0.1:11434/api/tags",
            timeout=3
        )

        response.raise_for_status()

        models = response.json().get("models", [])

        return any(
            model.get("name") == "qwen2.5:1.5b"
            for model in models
        )

    except (requests.RequestException, ValueError):

        return False


# SIDEBAR

with st.sidebar:

    st.title("🛡️ CyberSentinel AI")

    st.caption(
        "Agentic Cyber Threat Intelligence"
    )

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Investigate Complaint",
            "URL Analysis",
            "Investigation History",
            "Analyst Review",
            "Explainable AI",
            "Analyst Analytics",
            "System Information"
        ]
    )

    st.divider()

    
    st.subheader("System Status")

    if check_ollama():

        st.success("Ollama API available")

    else:

        st.warning("Ollama API unavailable")

    try:

        with memory.connect() as connection:

            connection.execute("SELECT 1")

        st.success("SQLite database connected")

    except Exception:

        st.error("Database connection failed")

    st.divider()

    st.caption("ML Engine: XGBoost V2")
    st.caption("LLM: Qwen2.5 1.5B")
    st.caption("Deployment: Local")
    st.caption("Version: 0.1.0")

    st.divider()

    st.caption(
        "CyberSentinel AI | Research Prototype"
    )


# OVERVIEW PAGE

if page == "Overview":

    review_stats = ReviewAnalytics().get_statistics()

    st.title("Threat Intelligence Overview")

    st.caption(
        "Investigation activity and security operations"
    )

    statistics = memory.get_statistics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Investigations",
        statistics["total_investigations"]
    )

    col2.metric(
        "Extracted Indicators",
        statistics["total_indicators"]
    )

    col3.metric(
        "Open Review Queue",
        review_stats["open_review_queue"]
    )

    col4.metric(
        "Completed Investigations",
        statistics["completed"]
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Investigation Status")

        status_data = pd.DataFrame({
            "Status": [
                "Completed",
                "Partial Success",
                "Failed",
                "No Targets"
            ],
            "Count": [
                statistics["completed"],
                statistics["partial_success"],
                statistics["failed"],
                statistics["no_targets"]
            ]
        })

        if status_data["Count"].sum() > 0:

            figure = px.pie(
                status_data,
                names="Status",
                values="Count",
                hole=0.65,
                color="Status",
                color_discrete_map={
                    "Completed": "#00D9A5",
                    "Partial Success": "#EAB308",
                    "Failed": "#EF4444",
                    "No Targets": "#64748B"
                }
            )

            figure.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend_title_text=""
            )

            st.plotly_chart(figure)

        else:

            st.info("No investigations recorded.")

    with right:

        st.subheader("Investigation Activity")

        history = memory.list_investigations(
            limit=100
        )

        if history:

            history_df = pd.DataFrame(history)

            history_df["timestamp"] = pd.to_datetime(
                history_df["timestamp"]
            )

            history_df["date"] = (
                history_df["timestamp"].dt.date
            )

            activity = (
                history_df.groupby("date")
                .size()
                .reset_index(name="Investigations")
            )

            figure = px.bar(
                activity,
                x="date",
                y="Investigations"
            )

            figure.update_traces(
                marker_color="#00D9A5"
            )

            figure.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis_title="Date (UTC)",
                yaxis_title="Investigations"
            )

            figure.update_yaxes(dtick=1)

            st.plotly_chart(figure)

            st.caption(
                "Activity from the latest 100 records."
            )

        else:

            st.info("No activity available.")

    st.divider()

    st.subheader("Recent Investigations")

    recent = memory.list_investigations(
        limit=10
    )

    if recent:

        recent_df = pd.DataFrame(recent)

        st.dataframe(
            recent_df,
            hide_index=True
        )

    else:

        st.info("No saved investigations.")


# PLACEHOLDER PAGES


elif page == "Investigate Complaint":

    st.title("Cybercrime Complaint Investigation")

    st.caption(
        "AI-powered technical investigation "
        "and evidence collection"
    )

    with st.form("complaint_form"):

        complaint = st.text_area(
            "Enter cybercrime complaint",
            height=250,
            max_chars=20000,
            placeholder=(
                "Describe the incident and include "
                "relevant URLs, domains, IP addresses "
                "or other technical indicators..."
            )
        )

        consent = st.checkbox(
            "Allow DNS and RDAP queries for "
            "extracted investigation targets."
        )

        submitted = st.form_submit_button(
            "Initiate AI Investigation",
            type="primary"
        )

    if submitted:

        if not complaint.strip():

            st.error("Please enter a complaint.")

        elif not consent:

            st.warning(
                "Please authorize external "
                "intelligence lookups."
            )

        else:

            st.session_state.pop(
                "complaint_result", None
            )

            try:

                with st.spinner(
                    "AI agent is planning and "
                    "executing the investigation..."
                ):

                    result = (
                        get_investigation_service()
                        .investigate_complaint(complaint)
                    )

                    st.session_state[
                        "complaint_result"
                    ] = result

            except Exception as error:

                st.error(
                    f"Investigation failed: {error}"
                )

    if "complaint_result" in st.session_state:

        render_report(
            st.session_state["complaint_result"]
        )


elif page == "URL Analysis":

    st.title("URL Threat Analysis")

    st.caption(
        "Investigate suspicious URLs using "
        "machine learning and threat intelligence"
    )

    with st.form("url_form"):

        url = st.text_input(
            "Enter URL",
            placeholder="https://example.com",
            max_chars=4096
        )

        consent = st.checkbox(
            "Allow external DNS and RDAP lookups."
        )

        submitted = st.form_submit_button(
            "Analyze URL",
            type="primary"
        )

    if submitted:

        if not url.strip():

            st.error("Please enter a URL.")

        elif not consent:

            st.warning(
                "Please authorize external lookups."
            )

        else:

            st.session_state.pop(
                "url_result", None
            )

            try:

                with st.spinner(
                    "Analyzing URL and collecting evidence..."
                ):

                    result = (
                        get_investigation_service()
                        .investigate_url(url)
                    )

                    st.session_state[
                        "url_result"
                    ] = result

            except Exception as error:

                st.error(
                    f"URL investigation failed: {error}"
                )

    if "url_result" in st.session_state:

        render_report(
            st.session_state["url_result"]
        )


elif page == "Investigation History":

    render_history_page()


elif page == "Analyst Review":

    render_review_page()
elif page == "Explainable AI":

    render_explainability_page()

elif page == "Analyst Analytics":

    render_analytics_page()

elif page == "System Information":

    st.title("System Information")

    st.caption(
        "CyberSentinel AI architecture and system status"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("AI Configuration")

        st.write("LLM: Qwen2.5 1.5B")
        st.write("Runtime: Ollama")
        st.write("ML Model: XGBoost V2")
        st.write("Explainability: SHAP")
        st.write("Deployment: Local")

        if check_ollama():

            st.success("Ollama is available.")

        else:

            st.warning("Ollama is unavailable.")

    with col2:

        st.subheader("System Architecture")

        st.write("Frontend: Streamlit")
        st.write("Database: SQLite")
        st.write("Backend: Python")
        st.write("Domain Intelligence: RDAP")
        st.write("Network Intelligence: DNS")
        st.write("Visualization: Plotly")

    st.divider()

    st.subheader("Model Evaluation")

    metrics = pd.DataFrame({
        "Metric": [
            "Accuracy",
            "Precision",
            "Recall",
            "F1 Score",
            "False Positive Rate"
        ],
        "Value": [
            "84.21%",
            "92.59%",
            "60.60%",
            "73.25%",
            "2.69%"
        ]
    })

    st.dataframe(
        metrics,
        hide_index=True
    )

    st.caption(
        "Results from the held-out dataset evaluation."
    )

    st.warning(
        "The ML model exhibits known path-related "
        "dataset bias. Predictions require analyst review."
    )

    st.info(
        "CyberSentinel AI is an experimental "
        "investigation support platform."
    )
