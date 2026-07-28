# Copyright (c) 2026, Karthikeyan and contributors
# For license information, please see license.txt

# import frappe
import frappe


def execute(filters=None):

    columns = get_columns()
    data = get_data(filters)

    # Add Rank
    for index, row in enumerate(data, start=1):
        row["rank"] = index

    return columns, data


def get_columns():

    return [

        {
            "label": "Rank",
            "fieldname": "rank",
            "fieldtype": "Int",
            "width": 70
        },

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
            "label": "Score",
            "fieldname": "total_score",
            "fieldtype": "Float",
            "width": 100
        },

        {
            "label": "Result",
            "fieldname": "result_status",
            "fieldtype": "Data",
            "width": 100
        }

    ]


def get_data(filters):

    conditions = ""
    values = {}

    if filters.get("challenge"):
        conditions += " AND challenge = %(challenge)s"
        values["challenge"] = filters["challenge"]

    return frappe.db.sql(
        f"""
        SELECT

            participant,
            challenge,
            total_score,
            result_status

        FROM
            `tabParticipant Submission`

        WHERE
            stage='Completed'
            {conditions}

        ORDER BY
            total_score DESC,
            participant ASC
        """,
        values,
        as_dict=True
    )