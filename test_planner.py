
import json
import time

from agents.planner import InvestigationPlanner


planner = InvestigationPlanner()


def display(data):
    print(json.dumps(data, indent=4))


print("=" * 65)
print("CYBERSENTINEL AI - INVESTIGATION PLANNER TEST")
print("=" * 65)


# TEST 1: Normal complaint

print("\n[TEST 1] Suspicious complaint")

complaint = """
I received a message claiming my bank account
would be suspended.

The message asked me to visit
https://secure-bank-verify.example/login

The sender provided this email:
support@secure-bank-verify.example
"""

start = time.time()

plan = planner.create_plan(complaint)

display(plan)

print(f"Execution time: {time.time() - start:.2f} seconds")


# TEST 2: Complaint without technical indicators

print("\n[TEST 2] No investigation targets")

complaint = """
Someone called me and asked for my banking password.
I did not provide any information.
"""

plan = planner.create_plan(complaint)

display(plan)

assert plan["status"] == "NO_TARGETS"
assert plan["steps"] == []


# TEST 3: Fabricated target rejection

print("\n[TEST 3] Hallucinated target rejection")

allowed_targets = [
    "https://google.com"
]

fake_plan = {
    "steps": [
        {
            "tool": "dns_lookup",
            "target": "https://google.com"
        },
        {
            "tool": "dns_lookup",
            "target": "https://invented-target.example"
        }
    ]
}

valid, rejected = planner.validate_plan(
    fake_plan,
    allowed_targets
)

display({
    "valid_steps": valid,
    "rejected_steps": rejected
})

assert len(valid) == 1
assert len(rejected) == 1


# TEST 4: Unauthorized tool rejection

print("\n[TEST 4] Unauthorized tool rejection")

fake_plan = {
    "steps": [
        {
            "tool": "execute_system_command",
            "target": "https://google.com"
        }
    ]
}

valid, rejected = planner.validate_plan(
    fake_plan,
    allowed_targets
)

display({
    "valid_steps": valid,
    "rejected_steps": rejected
})

assert valid == []
assert len(rejected) == 1


# TEST 5: Duplicate step rejection

print("\n[TEST 5] Duplicate step handling")

fake_plan = {
    "steps": [
        {
            "tool": "dns_lookup",
            "target": "https://google.com"
        },
        {
            "tool": "dns_lookup",
            "target": "https://google.com"
        }
    ]
}

valid, rejected = planner.validate_plan(
    fake_plan,
    allowed_targets
)

display({
    "valid_steps": valid,
    "rejected_steps": rejected
})

assert len(valid) == 1


# TEST 6: Fallback plan

print("\n[TEST 6] Deterministic fallback")

fallback = planner.fallback_plan(
    allowed_targets
)

display(fallback)

assert fallback[0]["tool"] == "full_investigation"


print("\nPLANNER TEST COMPLETED")

