
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from intelligence.explainability import explain_prediction
from src.validator import validate_url
from src.predictor import predict_url


def render_shap_chart(explanation):

    features = explanation.get(
        "top_features", []
    )

    if not features:

        st.info(
            "No SHAP feature contributions available."
        )

        return

    df = pd.DataFrame(features)

    df["absolute_contribution"] = (
        df["shap_value"].abs()
    )

    df = df.sort_values(
        "absolute_contribution",
        ascending=True
    )

    colors = [
        "#EF4444" if value > 0
        else "#00D9A5" if value < 0
        else "#64748B"
        for value in df["shap_value"]
    ]

    figure = go.Figure(
        go.Bar(
            x=df["shap_value"],
            y=df["feature"],
            orientation="h",
            marker_color=colors,
            text=df["shap_value"].round(4),
            textposition="outside",
            customdata=df["feature_value"],
            hovertemplate=(
                "Feature: %{y}<br>"
                "Feature value: %{customdata}<br>"
                "SHAP contribution: %{x:.4f}"
                "<extra></extra>"
            )
        )
    )

    figure.add_vline(
        x=0,
        line_color="#94A3B8",
        line_width=1
    )

    figure.update_layout(
        title="Feature Contributions",
        xaxis_title="SHAP contribution (log-odds)",
        yaxis_title="URL features",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=450,
        margin=dict(
            l=20,
            r=40,
            t=60,
            b=40
        )
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )

    left, right = st.columns(2)

    left.markdown(
        ":red[Positive contribution: Towards phishing]"
    )

    right.markdown(
        ":green[Negative contribution: Towards legitimate]"
    )

    st.subheader("Feature Contribution Details")

    st.dataframe(
        df[
            [
                "feature",
                "feature_value",
                "shap_value",
                "direction"
            ]
        ].sort_values(
            "shap_value",
            key=lambda values: values.abs(),
            ascending=False
        ),
        hide_index=True
    )

    st.caption(
        "SHAP values explain the model output "
        "in log-odds, not percentage probabilities."
    )


def render_explainability_page():

    st.title("Explainable AI")

    st.caption(
        "Understand the factors influencing "
        "the phishing detection model."
    )

    with st.form("explainability_form"):

        url = st.text_input(
            "Enter URL",
            placeholder="https://example.com",
            max_chars=4096
        )

        top_n = st.slider(
            "Number of features to display",
            min_value=5,
            max_value=25,
            value=10
        )

        submitted = st.form_submit_button(
            "Explain ML Prediction",
            type="primary"
        )

    if submitted:

        st.session_state.pop(
            "explainability_result", None
        )

        try:

            validated_url = validate_url(url)

            with st.spinner(
                "Calculating SHAP contributions..."
            ):

                prediction = predict_url(
                    validated_url
                )

                explanation = explain_prediction(
                    validated_url,
                    top_n=top_n
                )

            st.session_state[
                "explainability_result"
            ] = {
                "prediction": prediction,
                "explanation": explanation
            }

        except Exception as error:

            st.error(
                f"Explanation failed: {error}"
            )

    result = st.session_state.get(
        "explainability_result"
    )

    if result is None:

        return

    prediction = result["prediction"]
    explanation = result["explanation"]

    st.divider()

    st.code(
        prediction["url"],
        language=None
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "ML Classification",
        prediction["prediction"]
    )

    col2.metric(
        "ML Score",
        f'{prediction["risk_score"]}/100'
    )

    col3.metric(
        "Model Version",
        prediction["model_version"]
    )

    st.warning(
        "This is a preliminary ML classification. "
        "The model has known path-related dataset bias."
    )

    render_shap_chart(explanation)

    with st.expander("Raw Explanation Data"):

        st.json(explanation)

    st.info(
        "This analysis uses local ML inference. "
        "No website access, DNS lookup or "
        "RDAP lookup is performed."
    )
