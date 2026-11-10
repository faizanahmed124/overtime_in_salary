app_name = "overtime_in_salary"
app_title = "Overtime In Salary"
app_publisher = "Faizan"
app_description = "Show overtime in salary"
app_email = "Faizanahmed1295@gmail.com"
app_license = "mit"


doc_events = {
    "Attendance": {
        "on_submit": "overtime_in_salary.overtime_in_salary.utils.salary_triggers.on_attendance_change",
        "on_cancel": "overtime_in_salary.overtime_in_salary.utils.salary_triggers.on_attendance_change",
        "on_update_after_submit": "overtime_in_salary.overtime_in_salary.utils.salary_triggers.on_attendance_change",
    },
    "Additional Salary": {
        "on_submit": "overtime_in_salary.overtime_in_salary.utils.salary_triggers.on_additional_salary_change",
        "on_cancel": "overtime_in_salary.overtime_in_salary.utils.salary_triggers.on_additional_salary_change",
    },
    "Salary Structure Assignment": {
        "validate": [
            "overtime_in_salary.overtime_in_salary.employee_salary_info.validate_assignment_change",
            "overtime_in_salary.overtime_in_salary.assignment_base.set_base_from_employee",
        ]
    },
    "Employee": {
        "validate": "overtime_in_salary.overtime_in_salary.utils.employee_eobi.validate",
        "on_update": "overtime_in_salary.overtime_in_salary.utils.salary_triggers.on_employee_change",
    },
}
override_doctype_class = {
    "Leave Type": "overtime_in_salary.overtime_in_salary.overrides.leave_type.CustomLeaveType",
    # runs calculate_overtime itself (once, right after HRMS validate); no Salary Slip validate doc_event
    "Salary Slip": "overtime_in_salary.overtime_in_salary.salary_slip.CustomSalarySlip",
}

doctype_js = {
    "Salary Slip": "public/js/salary_slip.js",
    "Employee": "public/js/employee.js",
    "Salary Structure Assignment": "public/js/salary_structure_assignment.js",
}


# Apps
# ------------------