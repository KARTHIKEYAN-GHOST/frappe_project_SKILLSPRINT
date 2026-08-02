import frappe


def get_context(context):

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/participant_login"
        raise frappe.Redirect

    participant = frappe.db.exists(
        "Participant",
        {
            "user": frappe.session.user
        }
    )

    if not participant:
        frappe.throw("Participant not found.")

    submission_name = frappe.form_dict.submission

    if not submission_name:
        frappe.throw("Submission not found.")

    submission = frappe.get_doc(
        "Participant Submission",
        submission_name
    )

    if submission.participant != participant:
        frappe.throw("You are not allowed to view this result.")

    challenge = frappe.get_doc(
        "Challenge",
        submission.challenge
    )

    if challenge.status != "Published":
        frappe.throw("Results for this challenge have not been published yet.")

    participant_doc = frappe.get_doc(
        "Participant",
        participant
    )

    answers = []

    for row in submission.answers:

        question_text = frappe.db.get_value(
            "Challenge Question",
            row.question,
            "question"
        )

        answers.append({

            "question": question_text,

            "answer": row.answer,

            "maximum_marks": row.maximum_marks,

            "mark": row.mark

        })

    context.challenge = challenge
    context.participant = participant_doc
    context.submission = submission
    context.answers = answers