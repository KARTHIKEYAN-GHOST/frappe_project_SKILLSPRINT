import frappe

from skillsprint.utils.telegram import send_message


def after_notification(doc, method):

    if not doc.custom_telegram_id:
        return

    challenge = frappe.get_doc(
        doc.document_type,
        doc.document_name
    )

    participant = frappe.get_doc(
        "Participant",
        doc.custom_participant
    )

    submission = frappe.db.get_value(
        "Participant Submission",
        {
            "participant": doc.custom_participant,
            "challenge": challenge.name
        },
        ["total_score"],
        as_dict=True
    )

    if not submission:
        return

    message = (
        "SkillSprint Result Published\n\n"
        f"Hello {participant.full_name},\n\n"
        f"Challenge : {challenge.challenge_name}\n"
        f"Score : {submission.total_score} / {challenge.total_marks}\n\n"
        "Your evaluation has been completed and the results have been published.\n"
        "Congratulations and thank you for participating!"
    )

    # send_message(
    #     doc.custom_telegram_id,
    #     message
    # )
    
    enqueue_send_message(doc.custom_telegram_id, message)

def enqueue_send_message(id, message):
    frappe.enqueue(send_message, chat_id=id, message  = message )