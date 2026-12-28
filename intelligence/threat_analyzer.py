from intelligence.risk_engine import assess_risk
from intelligence.database import save_investigation
from intelligence.correlation import correlate_threat
from intelligence.explainability import explain_prediction
import json
from datetime import datetime, timezone

from src.predictor import predict_url

from intelligence.dns_intelligence import (
    analyze_dns
)

from intelligence.domain_intelligence import (
    analyze_domain
)


def analyze_threat(url):

    print("Running ML classification...")

    ml_result = predict_url(url)

    print("Collecting DNS intelligence...")

    dns_result = analyze_dns(
        ml_result["domain"]
    )

    print("Collecting registration intelligence...")

    domain_result = analyze_domain(
        ml_result["domain"]
    )

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "target": ml_result["url"],

        "machine_learning": {
            "prediction": ml_result["prediction"],
            "model_version": ml_result["model_version"],
            "risk_score": ml_result["risk_score"],
            "risk_level": ml_result["risk_level"],
            "model": ml_result["model"]
        },

        "dns_intelligence": dns_result,

        "domain_intelligence": domain_result,

        "website_accessed": False,

        "verification_status": "PENDING_ANALYST_REVIEW"
    }

    report["explainable_ai"] = explain_prediction(
        ml_result["url"]
    )

    report["historical_correlation"] = correlate_threat(
        ml_result["url"]
    )
    report["risk_assessment"] = assess_risk(
        report
    )
    report["investigation_id"] = save_investigation(
        report
    )

    return report


if __name__ == "__main__":

    print("=" * 55)
    print("       CYBERSENTINEL AI")
    print("       Unified Threat Analyzer")
    print("=" * 55)

    target = input("\nEnter URL: ")

    try:
        result = analyze_threat(target)

        print("\n===== THREAT INTELLIGENCE REPORT =====")
        print(json.dumps(result, indent=4))

    except ValueError as error:
        print(f"\nInvalid input: {error}")
