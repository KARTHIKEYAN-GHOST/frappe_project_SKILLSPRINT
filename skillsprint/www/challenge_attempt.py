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

    challenge_name = frappe.form_dict.challenge

    if not challenge_name:
        frappe.throw("Challenge not found.")

    participant = frappe.db.exists(
        "Participant",
        {
            "user": frappe.session.user
        }
    )

    if not participant:
        frappe.throw("Participant profile not found.")

    challenge = frappe.get_doc(
        "Challenge",
        challenge_name
    )

    context.challenge = challenge
    context.questions = challenge.questions

    context.error = None
    context.disable_form = False

    if challenge.status == "Draft":

        context.error = "This challenge has not started yet."
        context.disable_form = True

    elif challenge.status == "Closed":

        context.error = "This challenge has already ended."
        context.disable_form = True

    elif challenge.status == "Published":

        context.error = "This challenge has already been published."
        context.disable_form = True

    elif frappe.db.exists(
        "Participant Submission",
        {
            "participant": participant,
            "challenge": challenge.name
        }
    ):

        context.error = "You have already submitted this challenge."
        context.disable_form = True

    return context