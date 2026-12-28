
import pandas as pd

from urllib.parse import urlsplit
from pathlib import Path


DATA_PATH = (
    Path("data")
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

df = pd.read_csv(
    DATA_PATH,
    usecols=["URL", "label"]
)

# Original dataset labels:
# 1 = Legitimate
# 0 = Phishing

df["classification"] = df["label"].map({
    1: "LEGITIMATE",
    0: "PHISHING"
})

df["is_https"] = (
    df["URL"]
    .str.lower()
    .str.startswith("https://")
)

df["has_www"] = df["URL"].apply(
    lambda url: (
        urlsplit(url).hostname or ""
    ).lower().startswith("www.")
)

print("=" * 65)
print("CYBERSENTINEL AI - DATASET BIAS ANALYSIS")
print("=" * 65)

print("\n1. HTTPS DISTRIBUTION\n")

print(pd.crosstab(
    df["is_https"],
    df["classification"]
))

print("\n2. WWW DISTRIBUTION\n")

print(pd.crosstab(
    df["has_www"],
    df["classification"]
))

print("\n3. COMBINED URL FORMAT DISTRIBUTION\n")

print(pd.crosstab(
    [df["is_https"], df["has_www"]],
    df["classification"]
))

print("\n4. PERCENTAGE DISTRIBUTION BY CLASS\n")

print(
    pd.crosstab(
        [df["is_https"], df["has_www"]],
        df["classification"],
        normalize="columns"
    ).mul(100).round(2)
)

print("\n5. SAMPLE LEGITIMATE URLS\n")

print(
    df[df["label"] == 1]["URL"]
    .sample(10, random_state=42)
    .to_string(index=False)
)

print("\n6. SAMPLE PHISHING URLS\n")

print(
    df[df["label"] == 0]["URL"]
    .sample(10, random_state=42)
    .to_string(index=False)
)
