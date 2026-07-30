import frappe


def get_context(context):

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/participant_login"
        raise frappe.Redirect

    participant = frappe.db.exists("Participant",{"user": frappe.session.user})

    if not participant:
        frappe.local.flags.redirect_location = "/participant_registration"
        raise frappe.Redirect

    participant = frappe.get_doc("Participant", participant)

    context.participant = participant

    context.open_challenges = frappe.get_all("Challenge", filters={"status": "Open"}, fields=["name", "challenge_name", "start_date", "end_date"])

    context.submissions = frappe.get_all("Participant Submission", filters={"participant": participant.name}, fields=["name", "challenge", "stage", "total_score", "result_status"])

    return context