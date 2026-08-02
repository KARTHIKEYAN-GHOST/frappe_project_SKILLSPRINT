import frappe


def get_context(context):

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/participant_login"
        raise frappe.Redirect

    challenge_name = frappe.form_dict.challenge

    if not challenge_name:
        frappe.throw("Challenge not found.")

    challenge = frappe.get_doc(
        "Challenge",
        challenge_name
    )

    if challenge.status != "Published":
        frappe.throw("Leaderboard has not been published yet.")

    context.challenge = challenge

    leaderboard = frappe.get_all(
        "Participant Submission",
        filters={
            "challenge": challenge.name
        },
        fields=[
            "participant",
            "total_score"
        ],
        order_by="total_score desc, modified asc"
    )

    for index, row in enumerate(leaderboard, start=1):

        participant = frappe.get_doc(
            "Participant",
            row.participant
        )

        row.rank = index
        row.participant_name = participant.full_name

    context.leaderboard = leaderboard

    scores = [row.total_score for row in leaderboard]

    context.total_participants = len(scores)

    context.highest_score = max(scores) if scores else 0

    context.lowest_score = min(scores) if scores else 0

    context.average_score = (
        round(sum(scores) / len(scores), 2)
        if scores else 0
    )