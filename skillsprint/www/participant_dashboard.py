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

    participant_name = frappe.db.exists(
        "Participant",
        {
            "user": frappe.session.user
        }
    )

    if not participant_name:
        frappe.local.flags.redirect_location = "/participant_registration"
        raise frappe.Redirect

    participant = frappe.get_doc(
        "Participant",
        participant_name
    )

    context.participant = participant

    context.open_challenges = frappe.get_all(
        "Challenge",
        filters={
            "status": "Open"
        },
        fields=[
            "name",
            "challenge_name",
            "start_date",
            "end_date"
        ]
    )

    submissions = frappe.get_all(
        "Participant Submission",
        filters={
            "participant": participant.name
        },
        fields=[
            "name",
            "challenge",
            "stage",
            "total_score"
        ],
        order_by="creation desc"
    )

    for row in submissions:

        challenge = frappe.get_doc(
            "Challenge",
            row.challenge
        )

        row.challenge = challenge.challenge_name

    context.submissions = submissions

    results = []

    all_submissions = frappe.get_all(
        "Participant Submission",
        filters={
            "participant": participant.name
        },
        fields=[
            "name",
            "challenge",
            "total_score",
            "stage"
        ],
        order_by="creation desc"
    )

    for row in all_submissions:

        challenge = frappe.get_doc(
            "Challenge",
            row.challenge
        )

        if challenge.status == "Published":

            results.append({

                "name": row.name,

                "challenge": challenge.challenge_name,

                "challenge_id": challenge.name,

                "total_score": row.total_score

            })

    context.results = results

    context.published_challenges = frappe.get_all(

        "Challenge",

        filters={
            "status": "Published"
        },

        fields=[
            "name",
            "challenge_name"
        ]

    )

    return context