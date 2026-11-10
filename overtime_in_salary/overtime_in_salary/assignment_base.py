import frappe
from frappe.utils import flt

from overtime_in_salary.overtime_in_salary.base_update import get_base_for_employee


def set_base_from_employee(doc, method=None):
    """Salary Structure Assignment validate hook.

    Base khali/0 ho to Employee se bharta hai (form, import ya code, har tareeqe se bani
    assignment par): PERMANENT -> CTC, DAILY WAGES -> Basic Pay (per day rate).
    Jis assignment mein base pehle se likha ho use kabhi nahi badalta, aur khali ya zero
    amount se kuch overwrite nahi karta."""
    if doc.docstatus != 0 or flt(doc.base) or not doc.employee:
        return

    emp = frappe.db.get_value(
        "Employee", doc.employee, ["employment_type", "ctc", "custom_basic_pay"], as_dict=True
    )
    if not emp:
        return

    new_base = get_base_for_employee(emp.employment_type, emp.ctc, emp.custom_basic_pay)
    if flt(new_base):
        doc.base = flt(new_base)
