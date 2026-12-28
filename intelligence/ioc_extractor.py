
import re
import json
import ipaddress
from urllib.parse import urlsplit


PATTERNS = {
    "urls": r"""https?://[^\s<>"']+""",

    "domains": (
        r"\b(?:[a-zA-Z0-9]"
        r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+"
        r"[a-zA-Z]{2,63}\b"
    ),

    "ipv4": (
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
    ),

    "emails": (
        r"\b[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "md5": (
        r"\b[a-fA-F0-9]{32}\b"
    ),

    "sha1": (
        r"\b[a-fA-F0-9]{40}\b"
    ),

    "sha256": (
        r"\b[a-fA-F0-9]{64}\b"
    ),

    "phone_numbers": (
        r"(?<!\d)(?:\+91[\s-]?)?"
        r"[6-9]\d{9}(?!\d)"
    ),

    "upi_ids": (
        r"\b[A-Za-z0-9._-]+"
        r"@(?:ybl|ibl|axl|paytm|upi|okaxis|"
        r"okhdfcbank|oksbi|okicici)\b"
    )
}


def validate_ipv4(address):
    try:
        return ipaddress.ip_address(address).version == 4
    except ValueError:
        return False


def extract_iocs(text):

    results = {}

    for ioc_type, pattern in PATTERNS.items():

        matches = re.findall(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        cleaned = [
            match.rstrip(".,;:!?)]}")
            for match in matches
        ]

        results[ioc_type] = sorted(set(cleaned))

    # Remove invalid IP addresses
    results["ipv4"] = [
        ip for ip in results["ipv4"]
        if validate_ipv4(ip)
    ]

    # Extract hostnames from URLs
    domains = set(results["domains"])

    for url in results["urls"]:
        try:
            hostname = urlsplit(url).hostname

            if hostname and not validate_ipv4(hostname):
                domains.add(hostname.lower())

        except ValueError:
            continue

    results["domains"] = sorted(
        {domain.lower() for domain in domains}
    )

    # Count unique indicators within each category
    results["total_indicators"] = sum(
        len(values)
        for values in results.values()
        if isinstance(values, list)
    )

    return results


if __name__ == "__main__":

    sample_complaint = """
    I received a suspicious message asking me
    to verify my bank account.

    Website:
    https://secure-bank-verify.example/login

    Contact email:
    support@secure-bank-verify.example

    Observed IP address:
    192.0.2.45

    Invalid IP address:
    999.999.999.999

    Payment requested to:
    demo123@ybl

    Suspicious file hash:
    d41d8cd98f00b204e9800998ecf8427e
    """

    results = extract_iocs(sample_complaint)

    print("===== CYBERSENTINEL AI =====")
    print("IOC Extraction Engine\n")

    print(json.dumps(results, indent=4))
