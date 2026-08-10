import frappe


def get_context(context):

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/home"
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

    evaluator = frappe.db.exists(
        "Evaluator",
        {
            "evaluator": frappe.session.user
        }
    )

    if not evaluator:
        frappe.local.flags.redirect_location = "/evaluator_login"
        raise frappe.Redirect

    context.evaluator = frappe.get_doc("Evaluator", evaluator)

    assignments = frappe.get_all(
        "Evaluation Assignment",
        filters={
            "evaluator": evaluator
        },
        fields=[
            "name",
            "submission",
            "status"
        ]
    )

    evaluation_list = []

    for assignment in assignments:

        submission = frappe.get_doc(
            "Participant Submission",
            assignment.submission
        )

        participant = frappe.get_doc(
            "Participant",
            submission.participant
        )

        challenge = frappe.get_doc(
            "Challenge",
            submission.challenge
        )

        evaluation_list.append({

            "assignment": assignment.name,

            "submission": submission.name,

            "challenge": challenge.challenge_name,

            "participant": participant.full_name,

            "status": assignment.status

        })

    context.assignments = evaluation_list