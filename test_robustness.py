
from src.predictor import predict_url


test_cases = {
    "Legitimate root URLs": [
        "https://google.com",
        "https://github.com",
        "https://microsoft.com",
        "https://amazon.in",
        "https://wikipedia.org"
    ],

    "Legitimate URLs with paths": [
        "https://github.com/login",
        "https://github.com/openai",
        "https://www.google.com/search?q=python",
        "https://learn.microsoft.com/en-us/",
        "https://en.wikipedia.org/wiki/Cybersecurity",
        "https://www.amazon.in/gp/help/customer/display.html"
    ],

    "Synthetic suspicious URLs": [
        "https://secure-bank-verify.example/login",
        "https://account-update.example/verify",
        "https://wallet-confirm.example/reset-password",
        "http://192.0.2.45/login",
        "https://urgent-payment.example/confirm"
    ]
}


print("=" * 85)
print("CYBERSENTINEL AI - V2 ROBUSTNESS TEST")
print("=" * 85)


for category, urls in test_cases.items():

    print(f"\n{category}")
    print("-" * 85)

    for url in urls:

        try:

            result = predict_url(url)

            print(
                f"{url:65} "
                f"{result['prediction']:12} "
                f"{result['risk_score']:6.2f}"
            )

        except Exception as error:

            print(f"{url}: ERROR - {error}")
