
import json

from agents.executor import AgentExecutor


executor = AgentExecutor()


print("=" * 65)
print("CYBERSENTINEL AI - AGENT EXECUTOR TEST")
print("=" * 65)


# TEST 1: Suspicious banking complaint

print("\n[TEST 1] Suspicious banking complaint")

complaint = """
I received a message claiming that my bank account
would be suspended unless I verified my password.

The message contained this URL:

https://secure-bank-verify.example/login

The sender provided this email:

support@secure-bank-verify.example
"""

result = executor.execute_investigation(complaint)

print(json.dumps(result, indent=4))

assert result["status"] in (
    "COMPLETED",
    "PARTIAL_SUCCESS"
)


# TEST 2: Legitimate URL investigation

print("\n[TEST 2] Legitimate URL investigation")

complaint = """
I want to investigate the following website:

https://google.com
"""

result = executor.execute_investigation(complaint)

print(json.dumps(result, indent=4))

assert result["status"] in (
    "COMPLETED",
    "PARTIAL_SUCCESS"
)


# TEST 3: Complaint without technical indicators

print("\n[TEST 3] Complaint without indicators")

complaint = """
Someone called me and requested my banking password.
I refused to provide the information.
"""

result = executor.execute_investigation(complaint)

print(json.dumps(result, indent=4))

assert result["status"] == "NO_TARGETS"
assert result["tool_results"] == []


print("\nAGENT EXECUTOR TEST COMPLETED")
