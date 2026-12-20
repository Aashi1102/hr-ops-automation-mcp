import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import date
from HRMS import *
from utils import seed_services

emp, lv, mt, tk = EmployeeManager(), LeaveManager(), MeetingManager(), TicketManager()
seed_services(emp, lv, mt, tk)

print(lv.apply_leave(LeaveApplyRequest(emp_id="E004", leave_dates=[date(2026, 12, 24)])))
print(lv.get_leave_history("E004")) 