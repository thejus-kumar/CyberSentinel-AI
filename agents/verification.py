
import json

from datetime import datetime, timezone

from agents.memory import AgentMemory


VALID_DECISIONS = {
    "CONFIRMED_MALICIOUS",
    "CONFIRMED_BENIGN",
    "INCONCLUSIVE",
    "REQUIRES_FURTHER_INVESTIGATION"
}


class AnalystVerification:

    def __init__(self, memory=None):

        self.memory = memory or AgentMemory()

        self.initialize_database()

    def initialize_database(self):

        with self.memory.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS analyst_reviews (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    investigation_id INTEGER NOT NULL,

                    previous_status TEXT NOT NULL,

                    decision TEXT NOT NULL,

                    analyst TEXT NOT NULL,

                    notes TEXT NOT NULL,

                    reviewed_at TEXT NOT NULL,

                    FOREIGN KEY (investigation_id)
                    REFERENCES agent_investigations(id)
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_review_investigation
                ON analyst_reviews(investigation_id)
            """)

    def submit_review(
        self,
        investigation_id,
        decision,
        analyst,
        notes
    ):

        if decision not in VALID_DECISIONS:

            raise ValueError(
                "Invalid verification decision."
            )

        analyst = analyst.strip()
        notes = notes.strip()

        if not analyst:

            raise ValueError(
                "Analyst name is required."
            )

        if not notes:

            raise ValueError(
                "Review justification is required."
            )

        if len(analyst) > 100:

            raise ValueError(
                "Analyst name exceeds length limit."
            )

        if len(notes) > 5000:

            raise ValueError(
                "Review notes exceed length limit."
            )

        reviewed_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self.memory.connect() as connection:

            connection.execute("BEGIN IMMEDIATE")

            record = connection.execute("""
                SELECT *
                FROM agent_investigations
                WHERE id = ?
            """, (investigation_id,)).fetchone()

            if record is None:

                raise ValueError(
                    "Investigation does not exist."
                )

            previous_status = record[
                "verification_status"
            ]

            report = json.loads(
                record["report_json"]
            )

            investigation = json.loads(
                record["investigation_json"]
            )

            if decision in (
                "CONFIRMED_MALICIOUS",
                "CONFIRMED_BENIGN"
            ) and not report.get("complete_evidence"):

                raise ValueError(
                    "A confirmed decision requires "
                    "technical evidence."
                )

            review = {
                "decision": decision,
                "analyst": analyst,
                "notes": notes,
                "reviewed_at": reviewed_at
            }

            report["verification_status"] = decision

            report["analyst_review"] = review

            investigation[
                "verification_status"
            ] = decision

            connection.execute("""
                UPDATE agent_investigations

                SET
                    verification_status = ?,
                    investigation_json = ?,
                    report_json = ?

                WHERE id = ?

            """, (
                decision,
                json.dumps(investigation),
                json.dumps(report),
                investigation_id
            ))

            cursor = connection.execute("""
                INSERT INTO analyst_reviews (

                    investigation_id,
                    previous_status,
                    decision,
                    analyst,
                    notes,
                    reviewed_at

                )

                VALUES (?, ?, ?, ?, ?, ?)

            """, (
                investigation_id,
                previous_status,
                decision,
                analyst,
                notes,
                reviewed_at
            ))

            return cursor.lastrowid

    def get_review_history(
        self,
        investigation_id
    ):

        with self.memory.connect() as connection:

            rows = connection.execute("""
                SELECT *
                FROM analyst_reviews
                WHERE investigation_id = ?
                ORDER BY id DESC

            """, (investigation_id,)).fetchall()

        return [dict(row) for row in rows]

    def list_pending_reviews(self):

        with self.memory.connect() as connection:

            rows = connection.execute("""
                SELECT
                    id,
                    timestamp,
                    investigation_status,
                    indicator_count,
                    verification_status

                FROM agent_investigations

                WHERE verification_status IN (
                    'PENDING_ANALYST_REVIEW',
                    'REQUIRES_FURTHER_INVESTIGATION'
                )

                ORDER BY id DESC

            """).fetchall()

        return [dict(row) for row in rows]
