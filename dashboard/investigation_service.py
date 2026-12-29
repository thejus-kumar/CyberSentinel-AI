from intelligence.agent_risk import calculate_agent_risk
from agents.executor import AgentExecutor
from agents.report_generator import ReportGenerator
from agents.memory import AgentMemory
from src.validator import validate_url


class InvestigationService:

    def __init__(self):

        self.executor = AgentExecutor()
        self.generator = ReportGenerator()
        self.memory = AgentMemory()

    def investigate_complaint(self, complaint):

        if not isinstance(complaint, str):
            raise ValueError("Complaint must be text.")

        complaint = complaint.strip()

        if not complaint:
            raise ValueError("Complaint cannot be empty.")

        if len(complaint) > 20000:
            raise ValueError("Complaint exceeds length limit.")

        investigation = (
            self.executor.execute_investigation(
                complaint
            )
        )

        report = self.generator.generate_report(
            investigation
        )
        report["risk_assessments"] = (
            calculate_agent_risk(investigation)
        )
        
        investigation_id = (
            self.memory.save_investigation(
                complaint,
                investigation,
                report
            )
        )

        return {
            "investigation_id": investigation_id,
            "investigation": investigation,
            "report": report
        }

    def investigate_url(self, url):

        url = validate_url(url)

        complaint = (
            f"Technical investigation requested for URL: {url}"
        )

        return self.investigate_complaint(
            complaint
        )
