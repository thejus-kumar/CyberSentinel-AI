
import streamlit as st


def apply_dashboard_styles():

    st.markdown(
        """
        <style>

        /* Metric cards */

        [data-testid="stMetric"] {
            background-color: #161B22;
            border: 1px solid #30363D;
            border-radius: 10px;
            padding: 16px;
        }

        [data-testid="stMetric"]:hover {
            border-color: #00BFA5;
        }

        [data-testid="stMetricValue"] {
            color: #00BFA5;
            font-weight: 600;
        }

        /* Sidebar */

        [data-testid="stSidebar"] {
            border-right: 1px solid #30363D;
        }

        /* Main workspace */

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        /* Typography */

        h1, h2, h3 {
            letter-spacing: -0.3px;
        }

        /* Data tables */

        [data-testid="stDataFrame"] {
            border-radius: 8px;
        }

        /* Buttons */

        .stButton > button,
        .stDownloadButton > button {
            border-radius: 8px;
            font-weight: 500;
        }

        /* Expandable sections */

        [data-testid="stExpander"] {
            border-radius: 8px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
