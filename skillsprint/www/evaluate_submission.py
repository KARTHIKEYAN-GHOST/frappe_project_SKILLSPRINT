import frappe


def get_context(context):

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/evaluator_login"
        raise frappe.Redirect

    evaluator = frappe.db.exists(
        "Evaluator",
        {
            "evaluator": frappe.session.user
        }
    )

    if not evaluator:
        frappe.local.flags.redirect_location = "/evaluator_login"
        raise frappe.Redirect

    submission_name = frappe.form_dict.submission

    if not submission_name:
        frappe.throw("Submission not found.")

    submission = frappe.get_doc(
        "Participant Submission",
        submission_name
    )

    participant = frappe.get_doc(
        "Participant",
        submission.participant
    )

    challenge = frappe.get_doc(
        "Challenge",
        submission.challenge
    )

    assignment = frappe.db.exists(
        "Evaluation Assignment",
        {
            "submission": submission.name,
            "evaluator": evaluator
        }
    )

    if not assignment:
        frappe.throw("This submission is not assigned to you.")

    assignment_doc = frappe.get_doc(
        "Evaluation Assignment",
        assignment
    )

    context.assignment = assignment_doc
    context.submission = submission
    context.participant = participant
    context.challenge = challenge
    context.answers = submission.answers

    context.error = None
    context.disable_form = False

    if challenge.status == "Published":

        context.error = "Results for this challenge have already been published."
        context.disable_form = True

    elif assignment_doc.status == "Completed":

        context.error = "This submission has already been evaluated."
        context.disable_form = True

    elif assignment_doc.status == "Pending":

        assignment_doc.status = "In Progress"
        assignment_doc.save(ignore_permissions=True)

        if submission.stage == "Submitted":

            submission.stage = "Under Evaluation"
            submission.save(ignore_permissions=True)

    return context