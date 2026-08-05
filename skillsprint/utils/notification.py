import frappe


def create_result_notifications(challenge):

    participants = frappe.db.sql(
        """
        SELECT
            ps.participant,
            ps.total_score,
            p.user
        FROM
            `tabParticipant Submission` ps
        INNER JOIN
            `tabParticipant` p
        ON
            ps.participant = p.name
        WHERE
            ps.challenge = %(challenge)s
        """,
        {
            "challenge": challenge.name
        },
        as_dict=True,
    )

    for row in participants:

        notification = frappe.get_doc({

            "doctype": "Notification Log",

            "subject":
                f"Result Published - {challenge.challenge_name}",

            "type":
                "Alert",

            "document_type":
                "Challenge",

            "document_name":
                challenge.name,

            "custom_participant":
                row.participant

        })

        notification.insert(ignore_permissions=True)