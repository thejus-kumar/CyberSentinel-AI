
from src.predictor import predict_url

print("=" * 55)
print("          CYBERSENTINEL AI v0.1")
print("     AI-Powered Phishing Detection System")
print("=" * 55)

while True:

    url = input("\nEnter URL (or exit): ").strip()

    if url.lower() == "exit":
        print("\nCyberSentinel AI terminated.")
        break

    try:
        result = predict_url(url)

        print("\n" + "=" * 55)
        print("          THREAT ANALYSIS REPORT")
        print("=" * 55)

        print("URL           :", result["url"])
        print("Domain        :", result["domain"])
        print("Classification:", result["prediction"])
        print("Risk Score    :", result["risk_score"], "/ 100")
        print("Risk Level    :", result["risk_level"])
        print("AI Model      :", result["model"])

        print("=" * 55)

    except Exception as error:
        print("Analysis failed:", error)
