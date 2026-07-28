frappe.query_reports["Participant Result"] = {

    filters: [

        {
            fieldname: "challenge",
            label: "Challenge",
            fieldtype: "Link",
            options: "Challenge"
        },

        {
            fieldname: "participant",
            label: "Participant",
            fieldtype: "Link",
            options: "User"
        },

        {
            fieldname: "result_status",
            label: "Result",
            fieldtype: "Select",
            options: "\nPending\nPass\nFail"
        }

    ]

};