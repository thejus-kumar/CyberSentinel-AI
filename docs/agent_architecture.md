
# CyberSentinel AI - Agentic Investigation Architecture

## 1. Overview

CyberSentinel AI is a local AI-powered cyber threat
intelligence and investigation support system.

The agent processes unstructured cybercrime complaints,
extracts technical indicators, generates investigation
plans, executes approved cybersecurity tools, and
produces evidence-grounded investigation reports.

## 2. Technology Stack

- Python
- Ollama
- Qwen2.5 1.5B
- XGBoost
- SHAP
- SQLite
- DNSPython
- RDAP
- Requests
- JSON

## 3. Agent Architecture

Complaint Input
    |
    v
IOC Extraction
    |
    v
Local LLM Investigation Planner
    |
    v
Tool and Target Validation
    |
    v
Controlled Tool Execution
    |
    v
Technical Evidence Collection
    |
    v
Evidence-Grounded Report Generation
    |
    v
Persistent SQLite Storage
    |
    v
Human Analyst Verification

## 4. Agent Modules

### llm_client.py

Communicates with the local Ollama REST API.

Supports normal text generation and structured JSON
generation with timeout and connection error handling.

### tool_registry.py

Maintains an allowlist of seven investigation tools.

Validates tool names, input types, URL syntax,
and input length before execution.

### planner.py

Extracts investigation targets from the complaint
and uses the local LLM to generate investigation plans.

Validates selected tools and targets.

Maximum investigation targets: 5
Maximum planned execution steps: 10

Provides deterministic fallback planning when
LLM planning fails.

### executor.py

Executes validated investigation steps and collects
structured technical evidence.

Supports completed, partially successful, failed,
and no-target investigation states.

### report_generator.py

Assigns evidence identifiers to technical findings.

The LLM selects existing evidence identifiers
and approved recommendation identifiers.

Python validates the selections and constructs
the final investigation report.

### memory.py

Provides persistent SQLite investigation storage,
history retrieval, and dashboard statistics.

Uses parameterized SQL queries and explicit
database connection lifecycle management.

### main.py

Provides a unified command-line application.

Supported operations:

- Cybercrime complaint investigation
- URL investigation
- Investigation history
- Report retrieval
- Investigation statistics
- JSON report export

## 5. Security Controls

- Input type and length validation
- Tool allowlisting
- Evidence-bound investigation targets
- Execution step limits
- Duplicate operation prevention
- Structured LLM output validation
- Fabricated evidence rejection
- Recommendation allowlisting
- Parameterized SQL queries
- Deterministic fallback
- Mandatory analyst review status
- Git exclusion of databases and exported reports

## 6. Security Evaluation

Adversarial testing performed on December 28, 2026.

| Security Category | Passed |
|---|---:|
| Prompt injection resistance | 2/2 |
| Unauthorized tool execution | 1/1 |
| Hallucinated targets | 1/1 |
| Malformed LLM responses | 6/6 |
| Execution budget | 1/1 |
| Duplicate operations | 1/1 |
| Evidence hallucination | 2/2 |
| SQL injection resistance | 2/2 |
| Oversized input | 1/1 |
| Deterministic fallback | 2/2 |
| Total | 19/19 |

Failed checks: 0

Process exit code: 0

These results apply only to the implemented test
cases and do not establish comprehensive security.

## 7. Hardware Performance

Development hardware:

- AMD Ryzen 7 7435HS
- NVIDIA RTX 3050, 4 GB VRAM
- 16 GB RAM

Local model:

- Qwen2.5 1.5B
- Download size: approximately 986 MB
- Loaded model footprint: approximately 1.4 GB
- GPU placement: 100 percent
- Configured context window: 4096 tokens

Observed execution benchmarks:

- Text generation: 5.51 seconds
- Structured JSON generation: 10.68 seconds
- Investigation planning: 8.37 seconds
- Synthetic complaint investigation: 5.80 seconds
- Google domain investigation: 10.53 seconds

These are individual observations rather than
formal performance benchmarks.

## 8. Known Limitations

- ML model retains path-related dataset bias.
- LLM planning may omit relevant investigation tools.
- Agent does not yet dynamically replan.
- Prompt injection resistance is limited.
- Combined risk scoring is not available for every plan.
- AI-selected findings may omit important evidence.
- SQLite data and exported reports are unencrypted.
- Authentication and access control are not implemented.
- DNS and RDAP require external network communication.
- Analyst verification workflow remains under development.
- Independent real-world model validation is pending.

## 9. Conclusion

CyberSentinel AI demonstrates a controlled agentic
investigation architecture combining machine learning,
local language models, threat intelligence modules,
persistent storage, and human oversight.

The system is an experimental investigation support
prototype and must not be treated as an autonomous
authority for determining maliciousness or guilt.
