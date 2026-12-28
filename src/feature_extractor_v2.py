
import re
import ipaddress

from src.feature_extractor import (
    parse_url,
    get_domain_group
)


SUSPICIOUS_WORDS = [
    "login",
    "verify",
    "secure",
    "account",
    "update",
    "password",
    "signin",
    "confirm",
    "wallet",
    "bank",
    "payment",
    "reset",
    "bonus",
    "reward",
    "urgent"
]


def is_ip_address(hostname):

    try:
        ipaddress.ip_address(hostname)
        return 1
    except ValueError:
        return 0


def extract_features(url):

    _, parsed = parse_url(url)

    hostname = (parsed.hostname or "").lower()

    hostname = hostname.rstrip(".")

    hostname = hostname.encode("idna").decode("ascii")

    # Remove the leading www formatting convention
    if hostname.startswith("www."):
        hostname = hostname[4:]

    path = parsed.path or ""

    # Normalize an empty root path
    if path == "/":
        path = ""

    query = parsed.query or ""

    # Exclude protocol from lexical features
    content = hostname + path

    if query:
        content += "?" + query

    content_lower = content.lower()

    length = max(len(content), 1)

    letter_count = sum(
        c.isalpha() for c in content
    )

    digit_count = sum(
        c.isdigit() for c in content
    )

    special_count = sum(
        not c.isalnum() for c in content
    )

    domain_group = get_domain_group(
        "https://" + hostname
    )

    subdomain_count = 0

    if (
        domain_group
        and hostname.endswith("." + domain_group)
    ):
        prefix = hostname[
            :-(len(domain_group) + 1)
        ]

        subdomain_count = len(prefix.split("."))

    tld = hostname.split(".")[-1]

    suspicious_word_count = sum(
        word in content_lower
        for word in SUSPICIOUS_WORDS
    )

    features = {
        "url_length": len(content),
        "domain_length": len(hostname),
        "path_length": len(path),
        "query_length": len(query),
        "tld_length": len(tld),

        "is_domain_ip": is_ip_address(hostname),

        "subdomain_count": subdomain_count,

        "letter_count": letter_count,
        "digit_count": digit_count,
        "special_count": special_count,

        "letter_ratio": letter_count / length,
        "digit_ratio": digit_count / length,
        "special_ratio": special_count / length,

        "dot_count": content.count("."),
        "hyphen_count": content.count("-"),
        "underscore_count": content.count("_"),
        "at_count": content.count("@"),
        "equals_count": content.count("="),
        "question_count": content.count("?"),
        "ampersand_count": content.count("&"),

        "slash_count": (
            path.count("/") + query.count("/")
        ),

        "percent_count": content.count("%"),

        "encoded_char_count": len(
            re.findall(
                r"%[0-9a-fA-F]{2}",
                content
            )
        ),

        "suspicious_word_count": suspicious_word_count,

        "has_punycode": int(
            "xn--" in hostname
        )
    }

    return features
