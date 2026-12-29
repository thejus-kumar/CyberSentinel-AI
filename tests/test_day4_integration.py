
import unittest

from src.predictor import predict_url
from src.validator import validate_url

from agents.memory import AgentMemory
from agents.verification import AnalystVerification
from agents.review_analytics import ReviewAnalytics

from intelligence.explainability import explain_prediction

from dashboard.investigation_service import InvestigationService
from dashboard.components import render_report
from dashboard.history_page import render_history_page
from dashboard.review_page import render_review_page
from dashboard.explainability_page import render_explainability_page
from dashboard.analytics_page import render_analytics_page
from dashboard.styles import apply_dashboard_styles

from reports.pdf_generator import generate_pdf_report


class TestDay4Integration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.memory = AgentMemory()
        cls.verification = AnalystVerification()
        cls.analytics = ReviewAnalytics()

        records = cls.memory.list_investigations(limit=1)

        cls.record = (
            cls.memory.get_investigation(records[0]["id"])
            if records else None
        )

    def test_01_dashboard_modules(self):

        modules = [
            InvestigationService,
            render_report,
            render_history_page,
            render_review_page,
            render_explainability_page,
            render_analytics_page,
            apply_dashboard_styles
        ]

        for module in modules:
            self.assertTrue(callable(module))

    def test_02_database_connection(self):

        with self.memory.connect() as connection:

            result = connection.execute(
                "SELECT 1"
            ).fetchone()

            self.assertEqual(result[0], 1)

    def test_03_history_retrieval(self):

        self.assertIsNotNone(self.record)

        self.assertIn("investigation", self.record)
        self.assertIn("report", self.record)
        self.assertIn("verification_status", self.record)

    def test_04_review_statistics(self):

        stats = self.analytics.get_statistics()

        self.assertEqual(
            stats["total_investigations"],
            stats["reviewed_investigations"]
            + stats["unreviewed_investigations"]
        )

        self.assertGreaterEqual(
            stats["review_coverage"], 0
        )

        self.assertLessEqual(
            stats["review_coverage"], 100
        )

        self.assertEqual(
            stats["open_review_queue"],
            stats["pending_review"]
            + stats["requires_further_investigation"]
        )

    def test_05_audit_trail_consistency(self):

        records = self.memory.list_investigations(
            limit=1000
        )

        review_count = 0

        for item in records:

            history = self.verification.get_review_history(
                item["id"]
            )

            if not history:
                continue

            review_count += len(history)

            record = self.memory.get_investigation(
                item["id"]
            )

            self.assertEqual(
                history[0]["decision"],
                record["verification_status"]
            )

            self.assertEqual(
                record["report"]["verification_status"],
                record["verification_status"]
            )

            for newer, older in zip(
                history, history[1:]
            ):

                self.assertEqual(
                    newer["previous_status"],
                    older["decision"]
                )

        self.assertGreater(review_count, 0)

    def test_06_invalid_review_decision(self):

        self.assertIsNotNone(self.record)

        with self.assertRaises(ValueError):

            self.verification.submit_review(
                self.record["id"],
                "INVALID_DECISION",
                "Integration Test",
                "Testing invalid decision rejection."
            )

    def test_07_ml_prediction(self):

        urls = [
            "https://www.google.com",
            "https://secure-bank-verify.example/login"
        ]

        for url in urls:

            with self.subTest(url=url):

                result = predict_url(url)

                self.assertIn(
                    result["prediction"],
                    ["LEGITIMATE", "PHISHING"]
                )

                self.assertGreaterEqual(
                    result["risk_score"], 0
                )

                self.assertLessEqual(
                    result["risk_score"], 100
                )

    def test_08_shap_explanation(self):

        result = explain_prediction(
            "https://www.google.com",
            top_n=5
        )

        self.assertIn("top_features", result)

        self.assertEqual(
            len(result["top_features"]), 5
        )

        for feature in result["top_features"]:

            self.assertIn("feature", feature)
            self.assertIn("shap_value", feature)
            self.assertIn("direction", feature)

    def test_09_invalid_url_rejection(self):

        invalid_urls = [
            "javascript:alert(1)",
            "ftp://example.com",
            "https://",
            "https://user:password@example.com"
        ]

        for url in invalid_urls:

            with self.subTest(url=url):

                with self.assertRaises(ValueError):
                    validate_url(url)

    def test_10_pdf_generation(self):

        self.assertIsNotNone(self.record)

        pdf = generate_pdf_report(
            self.record["id"],
            self.record["investigation"],
            self.record["report"]
        )

        self.assertIsInstance(pdf, bytes)
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(len(pdf), 1000)

    def test_11_pdf_untrusted_text(self):

        investigation = {
            "complaint": "<script>test</script>"
        }

        report = {
            "report_title": "Integration Test",
            "investigation_status": "COMPLETED",
            "verification_status": "PENDING_ANALYST_REVIEW",
            "limitations": [
                "<script>alert(1)</script>",
                "Test & validation",
                "Risk score < 100"
            ]
        }

        pdf = generate_pdf_report(
            999999,
            investigation,
            report
        )

        self.assertTrue(pdf.startswith(b"%PDF"))


if __name__ == "__main__":

    unittest.main(verbosity=2)
