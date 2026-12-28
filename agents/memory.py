
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "intelligence" / "threats.db"


class AgentMemory:

    def __init__(self, db_path=DB_PATH):

        self.db_path = db_path
        self.initialize_database()

    @contextmanager
    def connect(self):

        connection = sqlite3.connect(self.db_path)

        connection.row_factory = sqlite3.Row

        try:

            yield connection

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()

    def initialize_database(self):

        with self.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS agent_investigations (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    timestamp TEXT NOT NULL,

                    complaint TEXT NOT NULL,

                    investigation_status TEXT NOT NULL,

                    planning_method TEXT NOT NULL,

                    report_generation_method TEXT NOT NULL,

                    indicator_count INTEGER NOT NULL,

                    successful_steps INTEGER NOT NULL,

                    failed_steps INTEGER NOT NULL,

                    verification_status TEXT NOT NULL,

                    investigation_json TEXT NOT NULL,

                    report_json TEXT NOT NULL

                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_agent_timestamp
                ON agent_investigations(timestamp)
            """)

    def save_investigation(
        self,
        complaint,
        investigation,
        report
    ):

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        summary = investigation["execution_summary"]

        with self.connect() as connection:

            cursor = connection.execute("""
                INSERT INTO agent_investigations (

                    timestamp,
                    complaint,
                    investigation_status,
                    planning_method,
                    report_generation_method,
                    indicator_count,
                    successful_steps,
                    failed_steps,
                    verification_status,
                    investigation_json,
                    report_json

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (

                timestamp,

                complaint,

                investigation["status"],

                investigation["planning_method"],

                report["report_generation_method"],

                investigation["indicators"]["total_indicators"],

                summary["successful_steps"],

                summary["failed_steps"],

                report["verification_status"],

                json.dumps(investigation),

                json.dumps(report)

            ))

            return cursor.lastrowid

    def get_investigation(self, investigation_id):

        with self.connect() as connection:

            row = connection.execute("""
                SELECT *
                FROM agent_investigations
                WHERE id = ?
            """, (investigation_id,)).fetchone()

        if row is None:

            return None

        result = dict(row)

        result["investigation"] = json.loads(
            result.pop("investigation_json")
        )

        result["report"] = json.loads(
            result.pop("report_json")
        )

        return result

    def list_investigations(self, limit=20):

        limit = max(1, min(int(limit), 100))

        with self.connect() as connection:

            rows = connection.execute("""
                SELECT
                    id,
                    timestamp,
                    investigation_status,
                    planning_method,
                    indicator_count,
                    successful_steps,
                    failed_steps,
                    verification_status

                FROM agent_investigations

                ORDER BY id DESC

                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    def get_statistics(self):

        with self.connect() as connection:

            row = connection.execute("""
                SELECT

                    COUNT(*) AS total_investigations,

                    COALESCE(SUM(
                        CASE
                            WHEN investigation_status = 'COMPLETED'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS completed,

                    COALESCE(SUM(
                        CASE
                            WHEN investigation_status = 'PARTIAL_SUCCESS'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS partial_success,

                    COALESCE(SUM(
                        CASE
                            WHEN investigation_status = 'FAILED'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS failed,

                    COALESCE(SUM(
                        CASE
                            WHEN investigation_status = 'NO_TARGETS'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS no_targets,

                    COALESCE(SUM(
                        CASE
                            WHEN verification_status = 'PENDING_ANALYST_REVIEW'
                            THEN 1 ELSE 0
                        END
                    ), 0) AS pending_review,

                    COALESCE(SUM(indicator_count), 0)
                        AS total_indicators

                FROM agent_investigations

            """).fetchone()

        return dict(row)
