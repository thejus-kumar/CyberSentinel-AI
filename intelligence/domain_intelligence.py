
import json
import ipaddress
from datetime import datetime, timezone
from urllib.parse import quote

import requests

from src.feature_extractor import get_domain_group


def analyze_domain(target):

    domain = get_domain_group(target)

    report = {
        "domain": domain,
        "registration_date": None,
        "expiration_date": None,
        "domain_age_days": None,
        "registrar": None,
        "status": [],
        "nameservers": [],
        "lookup_status": "UNKNOWN"
    }

    if not domain:
        report["lookup_status"] = "INVALID_DOMAIN"
        return report

    try:
        ipaddress.ip_address(domain)
        report["lookup_status"] = "IP_LITERAL"
        return report
    except ValueError:
        pass

    endpoint = (
        "https://rdap.org/domain/"
        + quote(domain, safe="")
    )

    try:

        response = requests.get(
            endpoint,
            timeout=10,
            headers={
                "Accept": "application/rdap+json"
            }
        )

        if response.status_code == 404:

            report["lookup_status"] = "NOT_FOUND"
            return report

        response.raise_for_status()

        data = response.json()

        report["lookup_status"] = "SUCCESS"

        report["status"] = data.get("status", [])

        for event in data.get("events", []):

            action = event.get("eventAction")
            date = event.get("eventDate")

            if action == "registration":
                report["registration_date"] = date

            elif action == "expiration":
                report["expiration_date"] = date

        if report["registration_date"]:

            registered = datetime.fromisoformat(
                report["registration_date"].replace(
                    "Z", "+00:00"
                )
            )

            if registered.tzinfo is None:
                registered = registered.replace(
                    tzinfo=timezone.utc
                )

            report["domain_age_days"] = (
                datetime.now(timezone.utc)
                - registered
            ).days

        for entity in data.get("entities", []):

            if "registrar" in entity.get("roles", []):

                report["registrar"] = entity.get(
                    "handle"
                )

                vcard = entity.get(
                    "vcardArray", []
                )

                if len(vcard) > 1:

                    for field in vcard[1]:

                        if field[0] == "fn":
                            report["registrar"] = field[3]

                break

        report["nameservers"] = [
            ns.get("ldhName")
            for ns in data.get("nameservers", [])
            if ns.get("ldhName")
        ]

    except requests.RequestException as error:

        report["lookup_status"] = "LOOKUP_FAILED"
        report["error"] = str(error)

    except (ValueError, TypeError) as error:

        report["lookup_status"] = "INVALID_RESPONSE"
        report["error"] = str(error)

    return report


if __name__ == "__main__":

    print("===== CYBERSENTINEL AI =====")
    print("RDAP Domain Intelligence\n")

    target = input("Enter domain or URL: ")

    result = analyze_domain(target)

    print(json.dumps(result, indent=4))
