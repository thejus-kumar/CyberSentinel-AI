
import time
from datetime import datetime, timezone

from agents.planner import InvestigationPlanner
from agents.tool_registry import ToolRegistry


class AgentExecutor:

    def __init__(self):

        self.planner = InvestigationPlanner()
        self.registry = ToolRegistry()

    def execute_investigation(self, complaint):

        start_time = time.time()

        print("[AGENT] Extracting indicators and planning...")

        plan = self.planner.create_plan(complaint)

        investigation = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "status": plan["status"],
            "planning_method": plan["planning_method"],
            "indicators": plan["indicators"],
            "allowed_targets": plan["allowed_targets"],
            "planned_steps": plan["steps"],
            "rejected_steps": plan["rejected_steps"],
            "tool_results": [],
            "execution_summary": {},
            "verification_status": "PENDING_ANALYST_REVIEW"
        }

        if plan["status"] == "NO_TARGETS":

            investigation["execution_summary"] = {
                "total_steps": 0,
                "successful_steps": 0,
                "failed_steps": 0,
                "execution_time_seconds": round(
                    time.time() - start_time, 2
                )
            }

            return investigation

        # Validate again immediately before execution

        steps, rejected = self.planner.validate_plan(
            {"steps": plan["steps"]},
            plan["allowed_targets"]
        )

        investigation["rejected_steps"].extend(rejected)

        successful_steps = 0
        failed_steps = 0

        for index, step in enumerate(steps, start=1):

            tool_name = step["tool"]
            target = step["target"]

            print(
                f"[AGENT] Step {index}/{len(steps)}: "
                f"{tool_name}"
            )

            print(f"[TARGET] {target}")

            tool_start = time.time()

            result = self.registry.execute(
                tool_name,
                target
            )

            result["step_number"] = index

            result["execution_time_seconds"] = round(
                time.time() - tool_start, 2
            )

            investigation["tool_results"].append(result)

            if result["status"] == "SUCCESS":

                successful_steps += 1
                print("[RESULT] SUCCESS")

            else:

                failed_steps += 1
                print("[RESULT] ERROR")

        if not steps or successful_steps == 0:

            investigation["status"] = "FAILED"

        elif failed_steps > 0:

            investigation["status"] = "PARTIAL_SUCCESS"

        else:

            investigation["status"] = "COMPLETED"

        investigation["execution_summary"] = {
            "total_steps": len(steps),
            "successful_steps": successful_steps,
            "failed_steps": failed_steps,
            "execution_time_seconds": round(
                time.time() - start_time, 2
            )
        }

        return investigation
