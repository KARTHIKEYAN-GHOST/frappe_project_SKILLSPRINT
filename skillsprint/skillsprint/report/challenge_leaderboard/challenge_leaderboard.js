// Copyright (c) 2026, Karthikeyan and contributors
// For license information, please see license.txt


frappe.query_reports["Challenge Leaderboard"] = {

    filters: [

        {
            fieldname: "challenge",
            label: "Challenge",
            fieldtype: "Link",
            options: "Challenge"
        }

    ]

};