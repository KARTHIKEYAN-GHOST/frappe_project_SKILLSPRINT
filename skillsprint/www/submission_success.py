import frappe


def get_context(context):

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/home"
        raise frappe.Redirect

    evaluator = frappe.db.exists(
                "Evaluator",
                {
                    "evaluator": frappe.session.user
                }
            )
    
    if evaluator:
        frappe.local.flags.redirect_location = "/evaluator_dashboard"
        raise frappe.Redirect

    return context