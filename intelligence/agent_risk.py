

from urllib.parse import urlsplit

from src.feature_extractor import get_domain_group
from intelligence.risk_engine import assess_risk


def calculate_agent_risk(investigation):

    collected = {}

    def get_target(target):

        if target not in collected:

            collected[target] = {
                "machine_learning": None,
                "dns_intelligence": None,
                "domain_intelligence": None,
                "historical_correlation": None
            }

        return collected[target]

    domain_evidence = {}

    for item in investigation["tool_results"]:

        if item["status"] != "SUCCESS":
            continue

        tool = item["tool"]
        target = item["target"]
        result = item["result"]

        hostname = urlsplit(target).hostname

        if not hostname:
            continue

        group = get_domain_group(target)

        if tool == "predict_phishing":

            get_target(target)[
                "machine_learning"
            ] = result

        elif tool == "full_investigation":

            record = get_target(target)

            for key in record:

                if key in result:
                    record[key] = result[key]

        elif tool == "dns_lookup":

            domain_evidence[
                (hostname, "dns_intelligence")
            ] = result

            get_target(target)

        elif tool == "domain_lookup":

            domain_evidence[
                (group, "domain_intelligence")
            ] = result

            get_target(target)

        elif tool == "historical_correlation":

            domain_evidence[
                (group, "historical_correlation")
            ] = result

            get_target(target)

    assessments = []

    for target, record in collected.items():

        hostname = urlsplit(target).hostname
        group = get_domain_group(target)

        for field, key in [
            ("dns_intelligence", hostname),
            ("domain_intelligence", group),
            ("historical_correlation", group)
        ]:

            if record[field] is None:

                record[field] = domain_evidence.get(
                    (key, field)
                )

        ml = record["machine_learning"]
        dns = record["dns_intelligence"]
        domain = record["domain_intelligence"]
        history = record["historical_correlation"]

        coverage = {
            "machine_learning": (
                ml is not None
            ),

            "dns_intelligence": (
                dns is not None
                and dns.get("status") in (
                    "RESOLVED",
                    "NXDOMAIN",
                    "NO_ADDRESS_RECORDS"
                )
            ),

            "domain_intelligence": (
                domain is not None
                and domain.get("domain_age_days")
                is not None
            ),

            "historical_correlation": (
                history is not None
            )
        }

        available = sum(coverage.values())

        scoring_sources = [
            coverage["machine_learning"],
            coverage["domain_intelligence"],
            coverage["historical_correlation"]
        ]

        if not any(scoring_sources):

            assessments.append({
                "target": target,
                "final_risk_score": None,
                "investigation_priority":
                    "INSUFFICIENT_EVIDENCE",
                "evidence_coverage": coverage,
                "coverage_percentage": available * 25,
                "evidence": [],
                "limitations": [
                    "No score-producing evidence available."
                ]
            })

            continue

        risk_input = {
            "machine_learning": (
                ml or {"risk_score": 0}
            ),

            "dns_intelligence": (
                dns or {}
            ),

            "domain_intelligence": (
                domain or {}
            ),

            "historical_correlation": (
                history or {
                    "confirmed_malicious_records": 0,
                    "previous_ml_phishing_flags": 0
                }
            )
        }

        assessment = assess_risk(risk_input)

        if ml is None:

            assessment["evidence"] = [
                item
                for item in assessment["evidence"]
                if item["source"] != "Machine Learning"
            ]

        for source, present in coverage.items():

            if not present:

                assessment["limitations"].append(
                    f"Unavailable evidence: {source}"
                )

        if available < 4:

            assessment["limitations"].append(
                "Score is based on incomplete evidence "
                "and must not be treated as a safety verdict."
            )

        assessment["target"] = target
        assessment["evidence_coverage"] = coverage

        assessment["coverage_percentage"] = (
            available * 25
        )

        assessments.append(assessment)

    return assessments
