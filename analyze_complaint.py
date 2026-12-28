
import json

from intelligence.ioc_extractor import extract_iocs
from src.predictor import predict_url


def analyze_complaint(text):

    indicators = extract_iocs(text)

    url_analysis = []

    for url in indicators["urls"]:

        try:
            result = predict_url(url)

            url_analysis.append({
                "url": result["url"],
                "domain": result["domain"],
                "prediction": result["prediction"],
                "risk_score": result["risk_score"],
                "risk_level": result["risk_level"]
            })

        except Exception as error:

            url_analysis.append({
                "url": url,
                "error": str(error)
            })

    report = {
        "indicators": indicators,
        "url_analysis": url_analysis,
        "summary": {
            "urls_found": len(indicators["urls"]),
            "domains_found": len(indicators["domains"]),
            "phishing_detected": sum(
                result.get("prediction") == "PHISHING"
                for result in url_analysis
            ),
            "total_indicators": (
                indicators["total_indicators"]
            )
        }
    }

    return report


if __name__ == "__main__":

    print("=" * 55)
    print("      CYBERSENTINEL AI")
    print("      Cybercrime Complaint Analyzer")
    print("=" * 55)

    print("\nPaste your complaint below.")
    print("Type END on a new line to finish.\n")

    lines = []

    while True:

        line = input()

        if line.strip() == "END":
            break

        lines.append(line)

    complaint = "\n".join(lines)

    report = analyze_complaint(complaint)

    print("\n===== INTELLIGENCE REPORT =====\n")

    print(json.dumps(report, indent=4))
