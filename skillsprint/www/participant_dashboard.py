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

    context.open_challenges = frappe.db.sql("""
        SELECT name, challenge_name, start_date, end_date
        FROM `tabChallenge`
        WHERE status = %s""",
        ("Open",),
        as_dict=True
        )

    submissions = frappe.db.sql("""
        SELECT name, challenge, stage, total_score
        FROM `tabParticipant Submission`
        WHERE participant = %s
        ORDER BY creation DESC""",
        (participant.name,),
        as_dict=True
        )

    for row in submissions:

        challenge = frappe.get_doc(
            "Challenge",
            row.challenge
        )

        row.challenge = challenge.challenge_name

    context.submissions = submissions

    results = []

    all_submissions = frappe.db.sql("""
        SELECT ps.name, ps.challenge, c.challenge_name, ps.total_score, ps.stage
        FROM `tabParticipant Submission` ps
        INNER JOIN `tabChallenge` c
            ON c.name = ps.challenge
        WHERE ps.participant = %s
        AND c.status = %s
        ORDER BY ps.creation DESC""",
        (participant.name, "Published"),
        as_dict=True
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

    context.published_challenges = frappe.db.sql("""
        SELECT name, challenge_name
        FROM `tabChallenge`
        WHERE status = %s""",
        ("Published",),
        as_dict=True
        )

    return context