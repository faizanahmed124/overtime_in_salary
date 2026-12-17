import frappe
from frappe.utils import flt, get_last_day, getdate, rounded

# Deduction components treated as EOBI (as named in the Salary Slip)
EOBI_COMPONENTS = {"EOBI"}


def _is_eobi(row):
    return (row.salary_component or "").strip().upper() in {c.upper() for c in EOBI_COMPONENTS}


def _is_daily_wages(employee):
    emp_type = frappe.db.get_value("Employee", employee, "employment_type") or ""
    return "daily" in emp_type.lower()


def _current_eobi_amount(doc, component):
    """Current EOBI amount, read fresh from the database (not from cache):
    1) the slip's Salary Structure, 2) otherwise the Salary Component's own amount."""
    if doc.get("salary_structure"):
        amount = frappe.db.get_value(
            "Salary Detail",
            {
                "parenttype": "Salary Structure",
                "parent": doc.salary_structure,
                "parentfield": "deductions",
                "salary_component": component,
            },
            "amount",
        )
        if amount is not None:
            return flt(amount)
    amount = frappe.db.get_value("Salary Component", component, "amount")
    return flt(amount) if amount else None


def _is_month_end_slip(doc):
    """True when the slip period ends on the last day of its month."""
    end = getdate(doc.end_date)
    return end >= getdate(get_last_day(end))


def adjust_eobi(doc, method=None):
    """Daily wages: deduct EOBI only once a month, in the slip that ends on the last day of the month,
    with the current amount from the Salary Structure. Permanent and all other employment types are not touched."""
    if not doc.employee or not doc.end_date or not doc.get("deductions"):
        return
    if not _is_daily_wages(doc.employee):
        return
    if not any(_is_eobi(d) for d in doc.deductions):
        return

    if _is_month_end_slip(doc):
        # Month-end slip: keep EOBI, with the current amount from the Salary Structure
        changed = False
        for d in doc.deductions:
            if not _is_eobi(d):
                continue
            amount = _current_eobi_amount(doc, d.salary_component)
            if amount is not None and flt(d.amount) != amount:
                d.amount = amount
                if d.meta.has_field("default_amount"):
                    d.default_amount = amount
                changed = True
        if changed:
            _recalculate_totals(doc)
        return

    # Mid-month slip: no EOBI
    doc.deductions = [d for d in doc.deductions if not _is_eobi(d)]
    for i, d in enumerate(doc.deductions, 1):
        d.idx = i

    _recalculate_totals(doc)


def _recalculate_totals(doc):
    """Recalculate total deduction and net pay from the remaining rows."""
    if hasattr(doc, "set_net_pay"):
        doc.set_net_pay()
        return

    # Fallback for HRMS versions without set_net_pay
    exchange_rate = flt(doc.get("exchange_rate")) or 1
    doc.total_deduction = sum(flt(d.amount) for d in doc.deductions)
    doc.net_pay = flt(doc.gross_pay) - flt(doc.total_deduction) - flt(doc.get("total_loan_repayment"))
    doc.rounded_total = rounded(doc.net_pay)
    if doc.meta.has_field("base_total_deduction"):
        doc.base_total_deduction = flt(doc.total_deduction) * exchange_rate
    if doc.meta.has_field("base_net_pay"):
        doc.base_net_pay = flt(doc.net_pay) * exchange_rate
    if doc.meta.has_field("base_rounded_total"):
        doc.base_rounded_total = rounded(doc.base_net_pay)