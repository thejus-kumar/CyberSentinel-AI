
import json

from pathlib import Path

from agents.executor import AgentExecutor
from agents.report_generator import ReportGenerator
from agents.memory import AgentMemory

from src.validator import validate_url


VERSION = "0.1.0"

BASE_DIR = Path(__file__).resolve().parent

EXPORT_DIR = BASE_DIR / "reports" / "exports"


class CyberSentinelAI:

    def __init__(self):

        self.executor = AgentExecutor()
        self.generator = ReportGenerator()
        self.memory = AgentMemory()

    def banner(self):

        print("\n" + "=" * 65)
        print("                  CYBERSENTINEL AI")
        print("       Agentic Cyber Threat Intelligence System")
        print(f"                     Version {VERSION}")
        print("=" * 65)

    def menu(self):

        print("\nMAIN MENU")
        print("-" * 40)
        print("1. Investigate cybercrime complaint")
        print("2. Investigate URL")
        print("3. View investigation history")
        print("4. Retrieve investigation report")
        print("5. View investigation statistics")
        print("6. Export investigation report")
        print("0. Exit application")

    def read_complaint(self):

        print("\nEnter the cybercrime complaint.")
        print("Type END on a separate line to finish.\n")

        lines = []

        while True:

            line = input()

            if line.strip().upper() == "END":

                break

            lines.append(line)

        return "\n".join(lines).strip()

    def investigate(self, complaint):

        if not complaint.strip():

            print("Complaint cannot be empty.")
            return

        print("\n[INFO] Starting investigation...")

        investigation = (
            self.executor.execute_investigation(
                complaint
            )
        )

        print("\n[INFO] Generating investigation report...")

        report = self.generator.generate_report(
            investigation
        )

        investigation_id = (
            self.memory.save_investigation(
                complaint,
                investigation,
                report
            )
        )

        print("\n[INFO] Investigation saved successfully.")

        print(
            f"Investigation ID: {investigation_id}"
        )

        self.display_report(report)

    def investigate_url(self):

        url = input("\nEnter URL: ").strip()

        try:

            url = validate_url(url)

        except ValueError as error:

            print(f"Invalid URL: {error}")
            return

        complaint = (
            f"Technical investigation requested for URL: {url}"
        )

        self.investigate(complaint)

    def display_report(self, report):

        print("\n" + "=" * 65)

        print(report["report_title"].upper())

        print("=" * 65)

        print(
            "Investigation status:",
            report["investigation_status"]
        )

        print(
            "Planning method:",
            report["planning_method"]
        )

        print(
            "Report generation:",
            report["report_generation_method"]
        )

        print(
            "Verification:",
            report["verification_status"]
        )

        print("\n--- EXTRACTED INDICATORS ---")

        indicators = report["indicators"]

        for category, values in indicators.items():

            if isinstance(values, list) and values:

                print(f"\n{category.upper()}:")

                for value in values:

                    print(f"  - {value}")

        print(
            "\nTotal indicators:",
            indicators["total_indicators"]
        )

        print("\n--- AI-SELECTED KEY FINDINGS ---")

        if not report["key_findings"]:

            print("No technical findings available.")

        for item in report["key_findings"]:

            print(
                f"\n[{item['evidence_id']}] "
                f"{item['source']}"
            )

            print("Target:", item["target"])
            print("Finding:", item["finding"])

        print("\n--- COMPLETE TECHNICAL EVIDENCE ---")

        for item in report["complete_evidence"]:

            print(
                f"\n[{item['evidence_id']}] "
                f"{item['source']}"
            )

            print("Target:", item["target"])
            print("Finding:", item["finding"])

        print("\n--- RECOMMENDED ACTIONS ---")

        for index, action in enumerate(
            report["recommended_actions"],
            start=1
        ):

            print(f"{index}. {action}")

        print("\n--- EXECUTION SUMMARY ---")

        for key, value in (
            report["execution_summary"].items()
        ):

            print(f"{key}: {value}")

        print("\n--- LIMITATIONS ---")

        for limitation in report["limitations"]:

            print(f"- {limitation}")

        print("\nAnalyst verification is required.")

        print("=" * 65)

    def display_history(self):

        history = self.memory.list_investigations()

        print("\nINVESTIGATION HISTORY")
        print("=" * 65)

        if not history:

            print("No saved investigations.")
            return

        for record in history:

            print(f"\nID: {record['id']}")

            print(
                "Timestamp:",
                record["timestamp"]
            )

            print(
                "Status:",
                record["investigation_status"]
            )

            print(
                "Indicators:",
                record["indicator_count"]
            )

            print(
                "Verification:",
                record["verification_status"]
            )

            print("-" * 40)

    def retrieve_report(self):

        investigation_id = int(
            input("\nEnter investigation ID: ")
        )

        record = self.memory.get_investigation(
            investigation_id
        )

        if record is None:

            print("Investigation not found.")
            return

        self.display_report(record["report"])

    def display_statistics(self):

        statistics = self.memory.get_statistics()

        print("\nINVESTIGATION STATISTICS")
        print("=" * 65)

        for key, value in statistics.items():

            label = key.replace("_", " ").title()

            print(f"{label}: {value}")

    def export_report(self):

        investigation_id = int(
            input("\nEnter investigation ID: ")
        )

        record = self.memory.get_investigation(
            investigation_id
        )

        if record is None:

            print("Investigation not found.")
            return

        EXPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = (
            EXPORT_DIR
            / f"investigation_{investigation_id}.json"
        )

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                record["report"],
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nReport exported successfully.")

        print(f"Location: {file_path}")

    def run(self):

        self.banner()

        while True:

            self.menu()

            try:

                choice = input(
                    "\nSelect an option: "
                ).strip()

                if choice == "1":

                    complaint = self.read_complaint()
                    self.investigate(complaint)

                elif choice == "2":

                    self.investigate_url()

                elif choice == "3":

                    self.display_history()

                elif choice == "4":

                    self.retrieve_report()

                elif choice == "5":

                    self.display_statistics()

                elif choice == "6":

                    self.export_report()

                elif choice == "0":

                    print("\nExiting CyberSentinel AI.")
                    break

                else:

                    print("Invalid option.")

            except KeyboardInterrupt:

                print("\nOperation cancelled.")

            except EOFError:

                break

            except Exception as error:

                print(f"\n[ERROR] {error}")


if __name__ == "__main__":

    application = CyberSentinelAI()

    application.run()
