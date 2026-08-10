import frappe
import requests


def get_settings():

    settings = frappe.get_single("Telegram")

    if not settings.enable:
        return None

    return {
        "token": settings.get_password("bot_token"),
        "username": settings.bot_username,
    }


def send_message(chat_id, message):

    settings = get_settings()

    if not settings:
        return False

    url = (
        f"https://api.telegram.org/bot"
        f"{settings['token']}/sendMessage"
    )
    print(url)

    try:

        response = requests.post(
            url,
            json={
                "chat_id": str(chat_id),
                "text": message,
            },
            timeout=15,
        )

        return response.ok

    except Exception:

        frappe.log_error(
            frappe.get_traceback(),
            "Telegram Notification Error"
        )

        return False


# def notify_challenge_published(challenge):

#     submissions = frappe.get_all(
#         "Participant Submission",
#         filters={
#             "challenge": challenge.name
#         },
#         fields=[
#             "name",
#             "participant",
#             "total_score"
#         ]
#     )

#     for row in submissions:

#         participant = frappe.get_doc(
#             "Participant",
#             row.participant
#         )

#         if not participant.telegram_id:
#             continue

#         message = (
#             "SkillSprint Result Published\n\n"
#             f"Hello {participant.full_name},\n\n"
#             f"Challenge : {challenge.challenge_name}\n"
#             f"Score : {row.total_score} / {challenge.total_marks}\n\n"
#             "Your evaluation has been completed and Results were Published.\n"
#             "Congratulations and thank you for participating!"
#         )

#         success = send_message(
#             participant.telegram_id,
#             message
#         )

#         if success:

#             frappe.logger().info(
#                 f"Telegram sent to {participant.full_name}"
#             )

#         else:

#             frappe.logger().error(
#                 f"Telegram failed for {participant.full_name}"
#             )