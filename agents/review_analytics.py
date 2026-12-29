
from agents.memory import AgentMemory
from agents.verification import AnalystVerification


class ReviewAnalytics:

    def __init__(self):

        self.memory = AgentMemory()

        self.verification = AnalystVerification(
            self.memory
        )

    def get_statistics(self):

        with self.memory.connect() as connection:

            total = connection.execute(
                """
                SELECT COUNT(*)
                FROM agent_investigations
                """
            ).fetchone()[0]

            total_reviews = connection.execute(
                """
                SELECT COUNT(*)
                FROM analyst_reviews
                """
            ).fetchone()[0]

            reviewed = connection.execute(
                """
                SELECT COUNT(DISTINCT investigation_id)
                FROM analyst_reviews
                """
            ).fetchone()[0]

            rows = connection.execute(
                """
                SELECT verification_status,
                       COUNT(*) AS count
                FROM agent_investigations
                GROUP BY verification_status
                """
            ).fetchall()

            statuses = {
                row["verification_status"]: row["count"]
                for row in rows
            }

        pending = statuses.get(
            "PENDING_ANALYST_REVIEW", 0
        )

        further = statuses.get(
            "REQUIRES_FURTHER_INVESTIGATION", 0
        )

        return {

            "total_investigations": total,

            "total_reviews": total_reviews,

            "reviewed_investigations": reviewed,

            "unreviewed_investigations": (
                total - reviewed
            ),

            "pending_review": pending,

            "confirmed_malicious": statuses.get(
                "CONFIRMED_MALICIOUS", 0
            ),

            "confirmed_benign": statuses.get(
                "CONFIRMED_BENIGN", 0
            ),

            "inconclusive": statuses.get(
                "INCONCLUSIVE", 0
            ),

            "requires_further_investigation": further,

            "open_review_queue": pending + further,

            "review_coverage": round(
                reviewed / total * 100, 2
            ) if total else 0
        }

    def get_analyst_activity(self):

        with self.memory.connect() as connection:

            rows = connection.execute(
                """
                SELECT analyst,
                       COUNT(*) AS total_reviews,
                       COUNT(DISTINCT investigation_id)
                           AS investigations_reviewed,
                       MAX(reviewed_at)
                           AS last_review
                FROM analyst_reviews
                GROUP BY analyst
                ORDER BY total_reviews DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    def get_review_timeline(self):

        with self.memory.connect() as connection:

            rows = connection.execute(
                """
                SELECT DATE(reviewed_at) AS date,
                       COUNT(*) AS reviews
                FROM analyst_reviews
                GROUP BY DATE(reviewed_at)
                ORDER BY date
                """
            ).fetchall()

        return [dict(row) for row in rows]
