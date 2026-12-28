
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from agents.executor import AgentExecutor
from agents.report_generator import ReportGenerator
from agents.memory import AgentMemory


def run_tests(memory):

    executor = AgentExecutor()
    generator = ReportGenerator()

    print("=" * 65)
    print("CYBERSENTINEL AI - AGENT MEMORY TEST")
    print("=" * 65)

    print("\n[TEST 1] Save investigation")

    complaint = """
    I received a suspicious banking message
    asking me to visit:

    https://secure-bank-verify.example/login
    """

    investigation = executor.execute_investigation(
        complaint
    )

    report = generator.generate_report(
        investigation
    )

    investigation_id = memory.save_investigation(
        complaint,
        investigation,
        report
    )

    print("Saved investigation ID:", investigation_id)

    assert investigation_id > 0

    print("\n[TEST 2] Retrieve investigation")

    record = memory.get_investigation(
        investigation_id
    )

    print(json.dumps({
        "id": record["id"],
        "status": record["investigation_status"],
        "indicator_count": record["indicator_count"],
        "verification_status": record["verification_status"],
        "report_title": record["report"]["report_title"]
    }, indent=4))

    assert record["complaint"] == complaint
    assert record["investigation"] == investigation
    assert record["report"] == report

    print("\n[TEST 3] Investigation history")

    history = memory.list_investigations()

    print(json.dumps(history, indent=4))

    assert any(
        item["id"] == investigation_id
        for item in history
    )

    print("\n[TEST 4] Dashboard statistics")

    statistics = memory.get_statistics()

    print(json.dumps(statistics, indent=4))

    assert statistics["total_investigations"] >= 1

    print("\n[TEST 5] Nonexistent investigation")

    record = memory.get_investigation(-1)

    assert record is None

    print("Nonexistent record handled correctly.")

    print("\nALL AGENT MEMORY TESTS PASSED")


with TemporaryDirectory() as directory:

    test_database = Path(directory) / "test_memory.db"

    memory = AgentMemory(test_database)

    run_tests(memory)
