import frappe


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


@frappe.whitelist(allow_guest = True)
def register_evaluator(full_name, email, password, confirm_password):

    if frappe.db.exists("Evaluator",{"user": frappe.session.user}):
        frappe.throw("Evaluator profile already exists.")

    if password != confirm_password:
        frappe.throw("Passwords don't Match. Try Again!")

    user = frappe.get_doc({"doctype": "User", "email": email, "first_name": full_name, "enabled": 1, "new_password": password})
    user.append("roles", {"role":"Evaluator"})
    user.insert(ignore_permissions=True)

    evaluator = frappe.get_doc({"doctype": "Evaluator", "evaluator": user.name, "full_name": full_name, "email": email})
    evaluator.insert(ignore_permissions=True)

    frappe.local.login_manager.login_as(email)

    frappe.msgprint("Evaluator created successfully.")


@frappe.whitelist(allow_guest=True)
def participant_login(email, password):

    try:

        frappe.local.login_manager.authenticate(user=email, pwd=password)

        frappe.local.login_manager.post_login()

    except Exception:

        return {"success": False, "message": "Invalid Email or Password."}

    return {"success": True, "redirect_to": "/participant_dashboard"}


@frappe.whitelist(allow_guest=True)
def evaluator_login(email, password):

    try:

        frappe.local.login_manager.authenticate(user=email, pwd=password)

        frappe.local.login_manager.post_login()

    except Exception:

        return {"success": False, "message": "Invalid Email or Password."}

    return {"success": True, "redirect_to": "/evaluator_dashboard"}