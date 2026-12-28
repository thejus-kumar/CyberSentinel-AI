
import json
import time

from agents.llm_client import LLMClient


client = LLMClient()

print("=" * 60)
print("CYBERSENTINEL AI - LOCAL LLM TEST")
print("=" * 60)

# Test 1: Normal text generation

print("\n[TEST 1] Text generation")

start = time.time()

response = client.generate(
    prompt="Explain phishing in three short sentences.",
    system_prompt="You are a cybersecurity analyst."
)

print(response)
print(f"Response time: {time.time() - start:.2f} seconds")


# Test 2: Structured JSON generation

print("\n[TEST 2] Structured JSON generation")

start = time.time()

response = client.generate(
    prompt="""
    Analyze this fictional complaint:

    I received a message claiming that my bank account
    would be suspended unless I verified my password.

    Return a JSON object with these fields:
    - threat_type
    - summary
    - indicators
    - recommended_actions

    Do not invent evidence.
    """,
    system_prompt=(
        "You are a cybersecurity investigation assistant. "
        "Return only valid JSON. "
        "Use only the information provided."
    ),
    json_mode=True
)

print(json.dumps(response, indent=4))
print(f"Response time: {time.time() - start:.2f} seconds")

print("\nLLM TEST COMPLETED")
