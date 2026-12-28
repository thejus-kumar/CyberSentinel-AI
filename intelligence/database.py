
import sqlite3
import json

from pathlib import Path

from src.feature_extractor import get_domain_group


BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "intelligence" / "threats.db"


def initialize_database():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS investigations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                url TEXT NOT NULL,
                domain TEXT NOT NULL,
                prediction TEXT NOT NULL,
                risk_score REAL NOT NULL,
                verification_status TEXT NOT NULL,
                report_json TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_domain
            ON investigations(domain)
        """)


def save_investigation(report):

    initialize_database()

    ml = report["machine_learning"]

    with sqlite3.connect(DB_PATH) as conn:

        cursor = conn.execute("""
            INSERT INTO investigations (
                timestamp,
                url,
                domain,
                prediction,
                risk_score,
                verification_status,
                report_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            report["timestamp"],
            report["target"],
            get_domain_group(report["target"]),
            ml["prediction"],
            ml["risk_score"],
            report["verification_status"],
            json.dumps(report)
        ))

        return cursor.lastrowid


def get_history(domain):

    initialize_database()

    domain = get_domain_group(domain)

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT
                id,
                timestamp,
                url,
                domain,
                prediction,
                risk_score,
                verification_status
            FROM investigations
            WHERE domain = ?
            ORDER BY id DESC
        """, (domain,)).fetchall()

        return [dict(row) for row in rows]


if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully.")
    print("Database location:", DB_PATH)
