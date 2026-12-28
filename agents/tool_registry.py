
from intelligence.ioc_extractor import extract_iocs
from intelligence.dns_intelligence import analyze_dns
from intelligence.domain_intelligence import analyze_domain
from intelligence.explainability import explain_prediction
from intelligence.correlation import correlate_threat
from intelligence.threat_analyzer import analyze_threat

from src.predictor import predict_url
from src.validator import validate_url


class ToolRegistry:

    def __init__(self):

        self.tools = {
            "extract_iocs": {
                "description": (
                    "Extract URLs, domains, IP addresses, "
                    "emails, hashes and other indicators "
                    "from complaint text."
                ),
                "function": extract_iocs,
                "input_type": "text"
            },

            "predict_phishing": {
                "description": (
                    "Perform preliminary ML-based "
                    "phishing classification."
                ),
                "function": predict_url,
                "input_type": "url"
            },

            "dns_lookup": {
                "description": (
                    "Collect DNS records and "
                    "domain resolution information."
                ),
                "function": analyze_dns,
                "input_type": "url"
            },

            "domain_lookup": {
                "description": (
                    "Collect RDAP registration details, "
                    "domain age and registrar information."
                ),
                "function": analyze_domain,
                "input_type": "url"
            },

            "explain_prediction": {
                "description": (
                    "Explain the ML prediction "
                    "using SHAP feature contributions."
                ),
                "function": explain_prediction,
                "input_type": "url"
            },

            "historical_correlation": {
                "description": (
                    "Search previous investigations "
                    "for related domain records."
                ),
                "function": correlate_threat,
                "input_type": "url"
            },

            "full_investigation": {
                "description": (
                    "Run the complete threat intelligence "
                    "pipeline and save the investigation."
                ),
                "function": analyze_threat,
                "input_type": "url"
            }
        }

    def list_tools(self):

        return [
            {
                "name": name,
                "description": tool["description"],
                "input_type": tool["input_type"]
            }
            for name, tool in self.tools.items()
        ]

    def execute(self, tool_name, target):

        if not isinstance(tool_name, str):
            return {
                "status": "ERROR",
                "error": "Tool name must be a string."
            }

        if tool_name not in self.tools:
            return {
                "status": "ERROR",
                "tool": tool_name,
                "error": "Unauthorized or unknown tool."
            }

        if not isinstance(target, str):
            return {
                "status": "ERROR",
                "tool": tool_name,
                "error": "Input must be a string."
            }

        if not target.strip():
            return {
                "status": "ERROR",
                "tool": tool_name,
                "error": "Empty input."
            }

        if len(target) > 20000:
            return {
                "status": "ERROR",
                "tool": tool_name,
                "error": "Input exceeds maximum length."
            }

        tool = self.tools[tool_name]

        try:

            if tool["input_type"] == "url":
                target = validate_url(target)

            result = tool["function"](target)

            return {
                "status": "SUCCESS",
                "tool": tool_name,
                "target": target,
                "result": result
            }

        except Exception as error:

            return {
                "status": "ERROR",
                "tool": tool_name,
                "error": str(error)
            }
