import frappe
from frappe.utils import getdate, today


def update_challenge_status():

    current_date = getdate(today())

    challenges = frappe.get_all(
        "Challenge",
        fields=[
            "name",
            "status",
            "start_date",
            "end_date"
        ]
    )

    for row in challenges:

        if not row.start_date or not row.end_date:
            continue

        challenge = frappe.get_doc("Challenge", row.name)

        if challenge.status == "Published":
            continue

        start = getdate(challenge.start_date)
        end = getdate(challenge.end_date)

        new_status = challenge.status

        if current_date < start:
            new_status = "Draft"

        elif start <= current_date <= end:
            new_status = "Open"

        elif current_date > end:
            new_status = "Closed"

        if new_status != challenge.status:

            challenge.db_set(
                "status",
                new_status,
                update_modified=False
            )

            frappe.db.commit()