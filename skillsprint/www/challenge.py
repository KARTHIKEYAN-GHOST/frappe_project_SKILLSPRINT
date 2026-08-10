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

    challenge = frappe.form_dict.name

    if not challenge:
        frappe.throw("Challenge not found.")

    doc = frappe.get_doc("Challenge", challenge)

    context.challenge = doc
    context.questions = doc.questions
    context.question_count = len(doc.questions)

    return context