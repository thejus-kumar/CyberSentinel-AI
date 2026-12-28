
import json
import ipaddress
from datetime import datetime, timezone

import dns.resolver
import dns.exception

from src.feature_extractor import parse_url


RECORD_TYPES = [
    "A",
    "AAAA",
    "MX",
    "NS",
    "TXT",
    "CNAME"
]


def analyze_dns(target):

    _, parsed = parse_url(target)
    hostname = parsed.hostname

    if not hostname:
        raise ValueError("Invalid domain.")

    resolver = dns.resolver.Resolver()

    # Prevent long waiting periods
    resolver.timeout = 2
    resolver.lifetime = 3

    report = {
        "domain": hostname,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "records": {},
        "errors": {},
        "resolves": None
    }

    # IP addresses do not require forward DNS
    try:
        ipaddress.ip_address(hostname)
        report["status"] = "IP_LITERAL"
        return report
    except ValueError:
        pass

    for record_type in RECORD_TYPES:

        try:
            answers = resolver.resolve(
                hostname,
                record_type
            )

            report["records"][record_type] = [
                answer.to_text()
                for answer in answers
            ]

        except dns.resolver.NXDOMAIN:

            report["status"] = "NXDOMAIN"
            report["resolves"] = False
            return report

        except dns.resolver.NoAnswer:

            report["records"][record_type] = []

        except dns.exception.DNSException as error:

            report["records"][record_type] = []
            report["errors"][record_type] = (
                type(error).__name__
            )

    has_address = bool(
        report["records"].get("A")
        or report["records"].get("AAAA")
    )

    if has_address:
        report["resolves"] = True
        report["status"] = "RESOLVED"

    elif report["errors"]:
        report["status"] = "INCOMPLETE"

    else:
        report["resolves"] = False
        report["status"] = "NO_ADDRESS_RECORDS"

    return report


if __name__ == "__main__":

    print("===== CYBERSENTINEL AI =====")
    print("DNS Intelligence Module\n")

    target = input("Enter domain or URL: ")

    result = analyze_dns(target)

    print(json.dumps(result, indent=4))
