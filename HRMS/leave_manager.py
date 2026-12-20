from collections import defaultdict
from typing import Dict

from HRMS.schemas import LeaveApplyRequest


class LeaveManager:
    def __init__(self):
        self.employee_leaves: Dict[str, Dict] = defaultdict(
            lambda: {"balance": 20, "history": []}
        )

    def get_leave_balance(self, employee_id: str) -> str:
        data = self.employee_leaves.get(employee_id)
        if data:
            return f"{employee_id} has {data['balance']} leave days remaining."
        return "Employee ID not found."

    def apply_leave(self, req: LeaveApplyRequest) -> str:
        employee_id = req.emp_id
        if employee_id not in self.employee_leaves:
            return "Employee ID not found."

        requested = len(req.leave_dates)
        available = self.employee_leaves[employee_id]["balance"]
        if available < requested:
            return f"Insufficient leave balance: requested {requested}, available {available}."

        # Next request_id across all employees
        all_ids = [
            rec["request_id"]
            for data in self.employee_leaves.values()
            for rec in data["history"]
        ]
        request_id = max(all_ids, default=0) + 1

        history = self.employee_leaves[employee_id]["history"]
        for d in req.leave_dates:
            history.append({
                "history_id": len(history) + 1,
                "emp_id": employee_id,
                "leave_date": d,          # a date object, as in the seed data
                "request_id": request_id,
            })

        self.employee_leaves[employee_id]["balance"] -= requested
        return (f"Leave applied for {requested} day(s). Remaining balance: "
                f"{self.employee_leaves[employee_id]['balance']}")
    

    def get_leave_history(self, employee_id: str) -> str:
        data = self.employee_leaves.get(employee_id)
        if not data:
            return "Employee ID not found."
        if not data["history"]:
            return f"No leave history for {employee_id}."
        dates = [r["leave_date"].strftime("%B %d, %Y") for r in data["history"]]
        return f"Leave history for {employee_id}: {', '.join(dates)}."

if __name__ == "__main__":
    lm = LeaveManager()
    print(lm.get_leave_history("E004"))