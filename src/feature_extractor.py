
import re
import ipaddress
from urllib.parse import urlsplit

import tldextract

# Use the bundled suffix list without network requests
extract_domain = tldextract.TLDExtract(
    suffix_list_urls=()
)

SUSPICIOUS_WORDS = [
    "login", "verify", "secure", "account",
    "update", "password", "signin", "confirm",
    "wallet", "bank", "payment", "reset",
    "bonus", "reward", "urgent"
]


def parse_url(url):
    url = str(url).strip()

    if "://" not in url:
        url = "http://" + url

    return url, urlsplit(url)


def get_domain_group(url):
    try:
        _, parsed = parse_url(url)
        hostname = parsed.hostname or ""

        parts = extract_domain(hostname)

        return (
            parts.top_domain_under_public_suffix
            or hostname
        )
    except ValueError:
        return ""


def is_ip_address(hostname):
    try:
        ipaddress.ip_address(hostname)
        return 1
    except ValueError:
        return 0


def extract_features(url):
    url, parsed = parse_url(url)

    hostname = parsed.hostname or ""
    parts = extract_domain(hostname)

    length = max(len(url), 1)

    letters = sum(c.isalpha() for c in url)
    digits = sum(c.isdigit() for c in url)
    special = sum(not c.isalnum() for c in url)

    features = {
        "url_length": len(url),
        "domain_length": len(hostname),
        "path_length": len(parsed.path),
        "query_length": len(parsed.query),
        "tld_length": len(parts.suffix),

        "is_domain_ip": is_ip_address(hostname),
        "is_https": int(parsed.scheme == "https"),

        "subdomain_count": (
            len(parts.subdomain.split("."))
            if parts.subdomain else 0
        ),

        "letter_count": letters,
        "digit_count": digits,
        "special_count": special,

        "letter_ratio": letters / length,
        "digit_ratio": digits / length,
        "special_ratio": special / length,

        "dot_count": url.count("."),
        "hyphen_count": url.count("-"),
        "underscore_count": url.count("_"),
        "at_count": url.count("@"),
        "equals_count": url.count("="),
        "question_count": url.count("?"),
        "ampersand_count": url.count("&"),
        "slash_count": url.count("/"),
        "percent_count": url.count("%"),

        "encoded_char_count": len(
            re.findall(r"%[0-9a-fA-F]{2}", url)
        ),

        "suspicious_word_count": sum(
            word in url.lower()
            for word in SUSPICIOUS_WORDS
        ),

        "has_punycode": int("xn--" in hostname),
    }

    return features


if __name__ == "__main__":
    test_url = (
        "http://secure-login.verify-account.example/"
        "reset?id=123"
    )

    print("URL:", test_url)
    print("\nExtracted features:\n")

    for name, value in extract_features(test_url).items():
        print(f"{name}: {value}")
