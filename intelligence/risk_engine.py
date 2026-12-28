
def assess_risk(report):

    ml = report["machine_learning"]

    dns = report["dns_intelligence"]

    domain = report["domain_intelligence"]

    history = report["historical_correlation"]

    score = ml["risk_score"] * 0.30

    evidence = [{
        "source": "Machine Learning",
        "description": "Weighted ML phishing score",
        "points": round(score, 2)
    }]

    limitations = [
    "ML scores are not calibrated probabilities.",
    "The model may miss phishing URLs.",
    "The model exhibits path-related dataset bias.",
    "ML classifications must not be treated as verified verdicts."
    ]

    age = domain.get("domain_age_days")

    if age is not None and age >= 0:

        if age < 30:

            score += 20

            evidence.append({
                "source": "RDAP",
                "description": "Recently registered domain",
                "points": 20
            })

        elif age < 180:

            score += 10

            evidence.append({
                "source": "RDAP",
                "description": "Relatively young domain",
                "points": 10
            })

    else:

        limitations.append(
            "Domain age unavailable."
        )

    if history["confirmed_malicious_records"] > 0:

        score += 30

        evidence.append({
            "source": "Historical Intelligence",
            "description": "Related confirmed malicious record",
            "points": 30
        })

    if dns.get("resolves") is not True:

        limitations.append(
            "No confirmed DNS address resolution."
        )

    if dns.get("errors"):

        limitations.append(
            "Some DNS queries were incomplete."
        )

    if history["previous_ml_phishing_flags"] > 0:

        limitations.append(
            "Previous ML flags are not verified evidence."
        )

    final_score = round(
        min(100, max(0, score)),
        2
    )

    if final_score >= 80:

        priority = "CRITICAL"

    elif final_score >= 50:

        priority = "HIGH"

    elif final_score >= 25:

        priority = "MEDIUM"

    else:

        priority = "LOW"

    return {
        "final_risk_score": final_score,

        "investigation_priority": priority,

        "scoring_method": (
            "Evidence-weighted heuristic v2"
        ),

        "evidence": evidence,

        "limitations": limitations,

        "analyst_review_required": True
    }
