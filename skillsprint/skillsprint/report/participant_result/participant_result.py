import frappe


def execute(filters=None):

    columns = get_columns()

    data = get_data(filters)

    return columns, data


def get_columns():

    return [

        {
            "label": "Participant",
            "fieldname": "participant",
            "fieldtype": "Link",
            "options": "User",
            "width": 220
        },

        {
            "label": "Challenge",
            "fieldname": "challenge",
            "fieldtype": "Link",
            "options": "Challenge",
            "width": 220
        },

        {
            "label": "Total Score",
            "fieldname": "total_score",
            "fieldtype": "Float",
            "width": 120
        },

        {
            "label": "Result",
            "fieldname": "result_status",
            "fieldtype": "Data",
            "width": 100
        },

        {
            "label": "Stage",
            "fieldname": "stage",
            "fieldtype": "Data",
            "width": 150
        },

        {
            "label": "Submitted On",
            "fieldname": "submitted_on",
            "fieldtype": "Datetime",
            "width": 180
        }

    ]


def get_data(filters):

    conditions = ""

    values = {}

    if filters.get("challenge"):
        conditions += " AND challenge=%(challenge)s"
        values["challenge"] = filters["challenge"]

    if filters.get("participant"):
        conditions += " AND participant=%(participant)s"
        values["participant"] = filters["participant"]

    if filters.get("result_status"):
        conditions += " AND result_status=%(result_status)s"
        values["result_status"] = filters["result_status"]

    return frappe.db.sql(
        f"""
        SELECT

            participant,
            challenge,
            total_score,
            result_status,
            stage,
            submitted_on

        FROM
            `tabParticipant Submission`

        WHERE
            1=1
            {conditions}

        ORDER BY
            submitted_on DESC
        """,
        values,
        as_dict=True,
    )