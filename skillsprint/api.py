import frappe
import json


@frappe.whitelist(allow_guest = True)
def register_participant(full_name, email, telegram_id, password, confirm_password):

    if frappe.db.exists("Participant",{"user": frappe.session.user}):
        frappe.throw("Participant profile already exists.")

    if password != confirm_password:
        frappe.throw("Passwords don't Match. Try Again!")

    user = frappe.get_doc({"doctype": "User", "email": email, "first_name": full_name, "enabled": 1, "new_password": password})
    user.append("roles", {"role":"Participant"})
    user.insert(ignore_permissions=True)

    participant = frappe.get_doc({"doctype": "Participant", "user": user.name, "full_name": full_name, "email": email, "telegram_id": telegram_id})
    participant.insert(ignore_permissions=True)

    frappe.local.login_manager.login_as(email)

    frappe.msgprint("Participant created successfully.")


@frappe.whitelist(allow_guest=True)
def participant_login(email, password):

    try:
        frappe.local.login_manager.authenticate(user=email, pwd=password)

        frappe.local.login_manager.post_login()

    except Exception:

        return {"success": False,"message": "Invalid Email or Password."}

    if not frappe.db.exists("Participant", {"user": email}):

        frappe.local.login_manager.logout()

        return {"success": False, "message": "This account is not registered as a Participant."}

    return {"success": True, "redirect_to": "/participant_dashboard"}


@frappe.whitelist(allow_guest=True)
def evaluator_login(email, password):

    try:

        frappe.local.login_manager.authenticate(user=email, pwd=password)

        frappe.local.login_manager.post_login()

    except Exception:

        return {"success": False, "message": "Invalid Email or Password."}

    if not frappe.db.exists("Evaluator", {"evaluator": email}):

        frappe.local.login_manager.logout()

        return {"success": False, "message": "This account is not an Evaluator."}

    return {"success": True, "redirect_to": "/evaluator_dashboard"}


@frappe.whitelist()
def submit_challenge(challenge, answers):

    if frappe.session.user == "Guest":
        frappe.throw("Please login first.")

    participant = frappe.db.exists("Participant", {"user": frappe.session.user})

    if not participant:
        frappe.throw("Participant profile not found.")

    if frappe.db.exists("Participant Submission", {"participant": participant, "challenge": challenge}):
        return {"success": False, "message": "You have already submitted this challenge."}

    answers = json.loads(answers)

    submission = frappe.new_doc("Participant Submission")

    submission.participant = participant
    submission.challenge = challenge
    submission.stage = "Submitted"

    challenge_doc = frappe.get_doc("Challenge", challenge)

    question_marks = {q.name: q.maximum_marks for q in challenge_doc.questions}

    for row in answers:
        submission.append("answers", {"question": row["question"], "answer": row["answer"], "maximum_marks": question_marks.get(row["question_name"],0)})
    
    submission.insert(ignore_permissions=True)

    return {"success": True}


@frappe.whitelist()
def submit_evaluation(submission, marks):

    if frappe.session.user == "Guest":
        frappe.throw("Please login first.")

    evaluator = frappe.db.exists("Evaluator", {"evaluator": frappe.session.user})

    if not evaluator:
        frappe.throw("Only evaluators can evaluate submissions.")

    assignment = frappe.db.exists("Evaluation Assignment", {"submission": submission, "evaluator": evaluator})

    if not assignment:
        frappe.throw("This submission is not assigned to you.")

    submission_doc = frappe.get_doc("Participant Submission", submission)

    marks = json.loads(marks)

    total_score = 0

    answer_map = {row.name: row for row in submission_doc.answers}

    for row in marks:

        answer = answer_map.get(row["answer"])

        if not answer:
            continue

        mark = float(row["mark"])

        if mark < 0:
            frappe.throw("Marks cannot be negative.")

        if mark > answer.maximum_marks:
            frappe.throw(f"Marks for a question cannot exceed {answer.maximum_marks}.")

        answer.mark = mark

        total_score += mark

    submission_doc.total_score = total_score
    submission_doc.stage = "Completed"

    submission_doc.save(ignore_permissions=True)

    assignment_doc = frappe.get_doc("Evaluation Assignment", assignment)

    assignment_doc.status = "Completed"

    assignment_doc.save(ignore_permissions=True)

    return {"success": True, "message": "Evaluation submitted successfully."}

@frappe.whitelist(allow_guest=True)
def telegram_webhook():
    pass