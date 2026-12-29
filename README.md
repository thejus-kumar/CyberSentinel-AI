# CyberSentinel AI

### Agentic AI-Powered Cyber Threat Intelligence and Fraud Detection System

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Machine Learning](https://img.shields.io/badge/ML-XGBoost-orange)
![LLM](https://img.shields.io/badge/LLM-Qwen2.5-purple)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Database](https://img.shields.io/badge/Database-SQLite-blue)
![Version](https://img.shields.io/badge/Version-1.0.0-green)
![Status](https://img.shields.io/badge/Status-Research_Prototype-yellow)

## Overview

CyberSentinel AI is a locally deployed, agentic AI-powered
cybersecurity research prototype designed to assist security
analysts in investigating suspicious URLs, digital fraud
complaints and indicators of compromise.

The system combines machine learning, explainable AI,
automated threat intelligence collection, evidence-based
risk assessment and human analyst verification through
a unified SOC-style dashboard.

The language model operates locally using Ollama, avoiding
the need for commercial LLM APIs.

## Key Features

- Automated complaint investigation
- Indicator of compromise (IOC) extraction
- Machine learning-based phishing URL detection
- DNS and RDAP domain intelligence
- Historical threat correlation
- SHAP-based model explainability
- Evidence-weighted investigation risk scoring
- Local agentic AI investigation planning
- Restricted and validated tool execution
- Evidence-grounded report generation
- Persistent SQLite investigation memory
- Human analyst verification and review history
- Analyst statistics and visualizations
- PDF, JSON and statistics CSV exports
- Streamlit-based SOC dashboard

## System Architecture

```mermaid
flowchart TD
    A[Complaint or Suspicious URL] --> B[Input Validation]
    B --> C[IOC Extraction]
    C --> D[Local LLM Investigation Planner]
    D --> E[Tool Registry and Plan Validation]

    E --> F[Phishing ML Model]
    E --> G[DNS Intelligence]
    E --> H[RDAP Intelligence]
    E --> I[Historical Correlation]
    E --> J[SHAP Explainability]

    F --> K[Evidence Collection]
    G --> K
    H --> K
    I --> K
    J --> K

    K --> L[Evidence-Grounded Report Generation]
    K --> M[Risk Assessment]
    L --> N[Investigation Report]
    M --> N

    N --> O[SQLite Investigation Memory]
    O --> P[SOC Dashboard]
    P --> Q[Human Analyst Verification]
    Q --> R[Review History and Analytics]
    P --> S[PDF and JSON Export]
    Q --> O
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Machine Learning | XGBoost, Scikit-learn |
| Data Processing | Pandas, NumPy |
| Explainable AI | SHAP |
| Local LLM | Qwen2.5 1.5B |
| LLM Runtime | Ollama |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Database | SQLite |
| DNS Intelligence | dnspython |
| Domain Intelligence | RDAP |
| PDF Reporting | ReportLab |
| Version Control | Git and GitHub |

## Machine Learning Performance

The phishing detection engine was developed using the
UCI PhiUSIIL Phishing URL Dataset.

The original dataset contains 235,795 records.
After duplicate URL removal, 235,370 records were used
for model development and evaluation.

The V2 model uses 25 lexical URL features and a
domain-grouped training, validation and test split.

### V2 Held-Out Test Results

| Metric | Result |
|---|---:|
| Accuracy | 84.21% |
| Precision | 92.59% |
| Recall | 60.60% |
| F1 Score | 73.25% |
| False Positive Rate | 2.69% |

An earlier model achieved substantially higher benchmark
accuracy but exhibited severe dataset-related bias.

V2 reduces dependence on protocol and URL formatting
artifacts. Path-related bias remains a known limitation.

These results are dataset-specific and do not establish
real-world phishing detection performance.

## Dashboard Modules

1. Overview
2. Investigate Complaint
3. URL Analysis
4. Investigation History
5. Analyst Review
6. Explainable AI
7. Analyst Analytics
8. System Information

## Repository Structure

```text
CyberSentinel-AI/
├── agents/          # Local AI agent framework
├── dashboard/       # Streamlit dashboard modules
├── intelligence/    # Cyber threat intelligence tools
├── src/             # ML features and prediction
├── models/          # Model metadata
├── reports/         # Evaluation and PDF reporting
├── docs/            # Technical documentation
├── tests/           # Integration tests
├── .streamlit/      # Dashboard configuration
├── app.py           # Dashboard entry point
├── main.py          # Agent CLI
├── train.py         # Original model training
├── train_v2.py      # V2 model training
├── requirements.txt
└── README.md
```

The dataset, trained model binaries, generated reports
and local investigation databases are intentionally
excluded from version control.

## Installation

### Prerequisites

- Python 3.13
- Git
- Ollama
- Internet access for initial dependency installation,
  dataset download and model download

### 1. Clone the repository

```powershell
git clone https://github.com/thejus-kumar/CyberSentinel-AI.git
cd CyberSentinel-AI
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Download the training dataset

Dataset source:
https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset

```powershell
New-Item -ItemType Directory -Force data | Out-Null

Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip" -OutFile "$env:TEMP\phiusiil.zip"

Expand-Archive "$env:TEMP\phiusiil.zip" -DestinationPath "$env:TEMP\phiusiil_dataset" -Force

$dataset = Get-ChildItem "$env:TEMP\phiusiil_dataset" -Recurse -Filter "PhiUSIIL_Phishing_URL_Dataset.csv" | Select-Object -First 1

if (-not $dataset) {
    throw "Dataset CSV not found."
}

Copy-Item $dataset.FullName "data/PhiUSIIL_Phishing_URL_Dataset.csv"
```

### 5. Train the phishing detection model

```powershell
python train_v2.py
```

This generates the V2 model binary required for inference.

### 6. Configure the local language model

Install Ollama from https://ollama.com/

```powershell
ollama pull qwen2.5:1.5b
ollama list
```

If the Ollama server is not already running:

```powershell
ollama serve
```

### 7. Launch CyberSentinel AI

```powershell
python -m streamlit run app.py
```

Open:

http://127.0.0.1:8501

### CLI Mode

```powershell
python main.py
```

## Example Investigation

Use the following synthetic complaint for demonstration:

I received a suspicious message claiming that my bank
account would be suspended unless I verified my identity
using https://secure-bank-verify.example/login.

The sender claimed to be
support@secure-bank-verify.example.

This is a synthetic cybersecurity investigation test.

The system can extract indicators, plan investigations,
execute approved tools, explain ML predictions and
generate a structured investigation report.

The reserved example domain is used for testing and
should not be classified as confirmed malicious.

## Security Architecture

- Allowlisted investigation tools
- Validation of AI-generated investigation targets
- Structured investigation planning
- Rejection of unauthorized tool requests
- Evidence reference validation
- Deterministic fallback when LLM output is invalid
- Input size restrictions
- Parameterized database operations
- Human-in-the-loop verification
- Local language model inference

DNS and RDAP queries may disclose investigated domains
to external infrastructure. The application does not
need to open or execute content from suspicious websites
during its URL intelligence workflow.

## Testing

Development-environment validation included:

- 11 of 11 integration tests passed
- 19 of 19 adversarial security checks passed
- Python compilation checks passed
- Dependency consistency checks passed

```powershell
python test_features_v2.py
python test_model.py
python test_security.py
python -m pip check
```

The integration suite requires a trained model and
existing investigation and analyst review records.

```powershell
python -m unittest discover -s tests -p "test_day4_integration.py" -v
```

These results apply to the tested development
environment and do not constitute a comprehensive
security audit.

## Known Limitations

- Dataset-related URL path bias remains present.
- ML scores are not calibrated probabilities.
- The V2 model may miss phishing URLs.
- Investigation risk weights are manually defined.
- Missing evidence can produce misleadingly low scores.
- Analyst identities are not authenticated.
- Review history is not cryptographically tamper-proof.
- DNS and RDAP intelligence require network access.
- Local LLM output quality and tool selection may vary.
- Independent real-world validation is not completed.

See the detailed documentation:

- [Agent Architecture](docs/agent_architecture.md)
- [Model Limitations](docs/model_limitations.md)

## Future Scope

- Improved phishing model generalization
- Independent dataset evaluation
- Probability calibration
- Unified evidence correlation
- Role-based access control
- Tamper-evident audit logging
- SIEM integration
- Containerized deployment
- STIX and TAXII intelligence integration

## Release Status

Version 1.0.0 is the initial functional research
prototype release.

## Developer

Thejus Kumar

Areas of interest: Cybersecurity, Machine Learning,
Agentic AI, Threat Intelligence and Cloud Computing.

GitHub: https://github.com/thejus-kumar

## Disclaimer

CyberSentinel AI is intended for educational,
research and authorized defensive cybersecurity use.

Automated classifications and risk assessments
are preliminary intelligence indicators and require
qualified human verification.
