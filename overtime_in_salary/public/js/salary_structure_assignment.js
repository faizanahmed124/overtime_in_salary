// Salary Structure Assignment: Employee select karte hi Base auto-fill hota hai.
// Rule base_update.py jaisa hi hai: PERMANENT -> CTC, DAILY WAGES -> Basic Pay.
frappe.ui.form.on("Salary Structure Assignment", {
	employee(frm) {
		fill_base_from_employee(frm);
	},
	refresh(frm) {
		// naya form jo Employee se khula ho (employee pehle se set, base khali)
		if (frm.is_new() && frm.doc.employee && !flt(frm.doc.base)) {
			fill_base_from_employee(frm);
		}
	},
});

function fill_base_from_employee(frm) {
	if (!frm.doc.employee || frm.doc.docstatus !== 0) return;

	frappe.db.get_value(
		"Employee",
		frm.doc.employee,
		["employment_type", "ctc", "custom_basic_pay"],
		(emp) => {
			if (!emp) return;
			const type = (emp.employment_type || "").toUpperCase().trim();
			let base = null;
			if (type === "PERMANENT") base = emp.ctc;
			else if (type === "DAILY WAGES") base = emp.custom_basic_pay;

			// khali/zero amount se existing base na mitayen
			if (!flt(base)) return;
			frm.set_value("base", flt(base));
		}
	);
}
