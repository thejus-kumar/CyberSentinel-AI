
import json

from agents.tool_registry import ToolRegistry


registry = ToolRegistry()

print("=" * 65)
print("CYBERSENTINEL AI - AGENT TOOL REGISTRY TEST")
print("=" * 65)


print("\n[TEST 1] Available tools")

print(json.dumps(
    registry.list_tools(),
    indent=4
))


print("\n[TEST 2] IOC extraction")

complaint = """
I received a suspicious message asking me to visit
https://secure-bank-verify.example/login
and contact support@secure-bank-verify.example.
"""

result = registry.execute(
    "extract_iocs",
    complaint
)

print(json.dumps(result, indent=4))


print("\n[TEST 3] ML classification")

result = registry.execute(
    "predict_phishing",
    "https://google.com"
)

print(json.dumps(result, indent=4))


print("\n[TEST 4] DNS intelligence")

result = registry.execute(
    "dns_lookup",
    "https://google.com"
)

print(json.dumps(result, indent=4))


print("\n[TEST 5] Unauthorized tool rejection")

result = registry.execute(
    "execute_system_command",
    "whoami"
)

print(json.dumps(result, indent=4))


print("\n[TEST 6] Invalid URL rejection")

result = registry.execute(
    "predict_phishing",
    "invalid"
)

print(json.dumps(result, indent=4))


print("\n[TEST 7] Empty input rejection")

result = registry.execute(
    "extract_iocs",
    ""
)

print(json.dumps(result, indent=4))


print("\n[TEST 8] Non-string input rejection")

result = registry.execute(
    "dns_lookup",
    12345
)

print(json.dumps(result, indent=4))


print("\nTOOL REGISTRY TEST COMPLETED")
