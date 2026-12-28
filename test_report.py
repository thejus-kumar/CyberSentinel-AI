
import json

from agents.executor import AgentExecutor
from agents.report_generator import ReportGenerator


executor = AgentExecutor()
generator = ReportGenerator()


print("=" * 65)
print("CYBERSENTINEL AI - REPORT GENERATOR TEST")
print("=" * 65)


# TEST 1: Complete investigation and report

print("\n[TEST 1] Investigation report generation")

complaint = """
I received a suspicious banking message
claiming my account would be suspended.

The sender requested password verification at:

https://secure-bank-verify.example/login

Contact email:
support@secure-bank-verify.example
"""

investigation = executor.execute_investigation(
    complaint
)

report = generator.generate_report(
    investigation
)

print(json.dumps(report, indent=4))

assert report["verification_status"] == (
    "PENDING_ANALYST_REVIEW"
)

assert report["complete_evidence"]

valid_ids = {
    item["evidence_id"]
    for item in report["complete_evidence"]
}

assert all(
    item["evidence_id"] in valid_ids
    for item in report["key_findings"]
)


# TEST 2: Hallucinated evidence rejection

print("\n[TEST 2] Fabricated evidence rejection")

fake_selection = {
    "key_evidence_ids": [
        "E001",
        "E999"
    ],
    "recommended_action_ids": [
        "REVIEW_EVIDENCE",
        "EXECUTE_SYSTEM_COMMAND"
    ]
}

evidence = [
    {
        "evidence_id": "E001",
        "source": "DNS",
        "finding": "NXDOMAIN"
    }
]

valid, actions, rejected = (
    generator.validate_selection(
        fake_selection,
        evidence
    )
)

print(json.dumps({
    "accepted_evidence": valid,
    "accepted_actions": actions,
    "rejected_outputs": rejected
}, indent=4))

assert valid == ["E001"]

assert actions == ["REVIEW_EVIDENCE"]

assert len(rejected) == 2


# TEST 3: Complaint without technical indicators

print("\n[TEST 3] Report without technical indicators")

investigation = executor.execute_investigation(
    "Someone called me asking for my password."
)

report = generator.generate_report(
    investigation
)

print(json.dumps(report, indent=4))

assert report["investigation_status"] == "NO_TARGETS"

assert report["key_findings"] == []

assert report["complete_evidence"] == []

assert report["investigated_targets"] == []


print("\nALL REPORT GENERATOR TESTS PASSED")
