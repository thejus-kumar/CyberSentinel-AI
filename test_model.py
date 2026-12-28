
from src.predictor import predict_url

test_urls = [
    "http://google.com",
    "https://google.com",
    "http://www.google.com",
    "https://www.google.com",

    "http://github.com",
    "https://github.com",
    "http://www.github.com",
    "https://www.github.com",

    "http://microsoft.com",
    "https://microsoft.com",
    "http://www.microsoft.com",
    "https://www.microsoft.com",

    "http://secure-bank-verify.example/login",
    "https://secure-bank-verify.example/login"
]

print("===== MODEL SENSITIVITY TEST =====\n")

for url in test_urls:

    result = predict_url(url)

    print(
        f"{url:50} "
        f"{result['prediction']:12} "
        f"{result['risk_score']:7.2f}"
    )
