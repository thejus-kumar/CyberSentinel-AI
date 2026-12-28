
from src.feature_extractor_v2 import extract_features

urls = [
    "http://google.com",
    "https://google.com",
    "http://www.google.com",
    "https://www.google.com"
]

baseline = extract_features(urls[0])

print("===== FEATURE CONSISTENCY TEST =====\n")

for url in urls:

    features = extract_features(url)

    consistent = features == baseline

    print(
        f"{url:35} "
        f"{'PASS' if consistent else 'FAIL'}"
    )

    assert consistent, "Feature mismatch detected."

print("\nAll feature consistency tests passed.")

print("Total features:", len(baseline))
