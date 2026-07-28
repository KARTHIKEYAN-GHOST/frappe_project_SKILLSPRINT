# Copyright (c) 2026, Karthikeyan and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class EvaluationAssignment(Document):

    def before_validate(self):
        self.set_defaults()

    def validate(self):
        self.validate_submission()
        self.validate_evaluator()
        self.prevent_duplicate_assignment()

    def after_insert(self):
        self.update_challenge_status()

    def set_defaults(self):

        if not self.status:
            self.status = "Assigned"

    def validate_submission(self):

        if not self.submission:
            frappe.throw("Please select a Participant Submission.")

        if not frappe.db.exists(
            "Participant Submission",
            self.submission
        ):
            frappe.throw(
                "Participant Submission does not exist."
            )

        submission = frappe.get_doc(
            "Participant Submission",
            self.submission
        )

        if submission.stage == "Released":
            frappe.throw(
                "Released submissions cannot be assigned."
            )

    def validate_evaluator(self):

        if not self.evaluator:
            frappe.throw(
                "Please select an Evaluator."
            )

        if not frappe.db.exists(
            "Evaluator",
            self.evaluator
        ):
            frappe.throw(
                "Selected Evaluator does not exist."
            )

        evaluator = frappe.get_doc(
            "Evaluator",
            self.evaluator
        )

        roles = frappe.get_roles(
            evaluator.evaluator
        )

        if "Evaluator" not in roles:
            frappe.throw(
                "Selected user does not have the Evaluator role."
            )

        if evaluator.evaluator == "Administrator":
            frappe.throw(
                "Administrator cannot be an evaluator."
            )

    def prevent_duplicate_assignment(self):

        duplicate = frappe.db.exists(
            "Evaluation Assignment",
            {
                "submission": self.submission,
                "name": ["!=", self.name]
            }
        )

        if duplicate:
            frappe.throw(
                "This submission has already been assigned."
            )

    def update_challenge_status(self):

        submission = frappe.get_doc(
            "Participant Submission",
            self.submission
        )

        challenge = frappe.get_doc(
            "Challenge",
            submission.challenge
        )

        if challenge.status == "Closed":

            challenge.db_set(
                "status",
                "Evaluation",
                update_modified=False
            )