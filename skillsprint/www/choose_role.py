import frappe

def get_context(context):
    
    evaluator = frappe.db.exists(
        "Evaluator",
        {
            "evaluator": frappe.session.user 
        }
    )

    if evaluator:
        frappe.local.flags.redirect_location = "/evaluator_dashboard"
        raise frappe.Redirect

    participant = frappe.db.exists(
        "Participant",
        {
            "user": frappe.session.user
        }
    )

    if participant:
        frappe.local.flags.redirect_location = "/participant_dashboard"
        raise frappe.Redirect

    return context