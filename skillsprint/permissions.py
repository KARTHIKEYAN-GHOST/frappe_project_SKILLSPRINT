import frappe

def participant_submission_query(user):

    roles = frappe.get_roles(user)

    if "System Manager" in roles:
        return ""

    if user == "Administrator":
        return ""

    if "Participant" in roles:

        participant = frappe.db.get_value(
            "Participant",
            {
                "user": user
            },
            "name"
        )

        if not participant:
            return "1=0"

        return f"`tabParticipant Submission`.participant = '{participant}'"

    if "Evaluator" in roles:

        evaluator = frappe.db.get_value(
            "Evaluator",
            {
                "evaluator": user
            },
            "name"
        )

        if not evaluator:
            return "1=0"

        return f"""
            `tabParticipant Submission`.name IN
            (
                SELECT submission
                FROM `tabEvaluation Assignment`
                WHERE evaluator='{evaluator}'
            )
        """

    return "1=0"

def evaluation_assignment_query(user):

    roles = frappe.get_roles(user)

    if "System Manager" in roles:
        return ""

    if user == "Administrator":
        return ""

    if "Evaluator" in roles:

        evaluator = frappe.db.get_value(
            "Evaluator",
            {
                "evaluator": user
            },
            "name"
        )

        if not evaluator:
            return "1=0"

        return f"`tabEvaluation Assignment`.evaluator = '{evaluator}'"

    return "1=0"

def has_submission_permission(doc, user=None, permission_type=None):

    user = user or frappe.session.user

    roles = frappe.get_roles(user)

    if user == "Administrator":
        return True

    if "System Manager" in roles:
        return True

    if "Participant" in roles:

        participant = frappe.db.get_value(
            "Participant",
            {
                "user": user
            },
            "name"
        )

        return doc.participant == participant

    if "Evaluator" in roles:

        evaluator = frappe.db.get_value(
            "Evaluator",
            {
                "evaluator": user
            },
            "name"
        )

        return frappe.db.exists(
            "Evaluation Assignment",
            {
                "submission": doc.name,
                "evaluator": evaluator
            }
        )

    return False


def has_assignment_permission(doc, user=None, permission_type=None):

    user = user or frappe.session.user

    roles = frappe.get_roles(user)

    if user == "Administrator":
        return True

    if "System Manager" in roles:
        return True

    if "Evaluator" in roles:

        evaluator = frappe.db.get_value(
            "Evaluator",
            {
                "evaluator": user
            },
            "name"
        )

        return doc.evaluator == evaluator

    return False