
import json

from intelligence.database import get_history


def correlate_threat(target):

    history = get_history(target)

    phishing_count = sum(
        record["prediction"] == "PHISHING"
        for record in history
    )

    verified_count = sum(
        record["verification_status"]
        == "CONFIRMED_MALICIOUS"
        for record in history
    )

    return {
        "previously_seen": bool(history),

        "previous_investigations": len(history),

        "previous_ml_phishing_flags": phishing_count,

        "confirmed_malicious_records": verified_count,

        "highest_previous_ml_score": max(
            (
                record["risk_score"]
                for record in history
            ),
            default=None
        ),

        "recent_history": history[:5]
    }


if __name__ == "__main__":

    target = input("Enter domain or URL: ")

    print(json.dumps(
        correlate_threat(target),
        indent=4
    ))
