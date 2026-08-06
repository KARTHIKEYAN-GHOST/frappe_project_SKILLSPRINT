# Copyright (c) 2026, Karthikeyan and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, getdate


class ParticipantSubmission(Document):

    def before_validate(self):
        self.set_participant()
        self.set_defaults()

    def validate(self):

        if (
            not self.is_new()
            and self.get_doc_before_save()
            and self.get_doc_before_save().stage == "Completed"
            ):
            frappe.throw(
                "Completed submissions cannot be modified."
            )

        self.validate_participant()
        self.validate_challenge()
        self.prevent_duplicate_submission()
        self.validate_answers()
        self.validate_marks()
        self.validate_answer_changes()

    def before_save(self):
        self.calculate_total_score()
        self.update_stage()
        self.calculate_result()

    def on_update(self):
        self.update_assignment_status()

    def set_participant(self):

        if not self.is_new():
            return

        user = frappe.session.user

        if user == "Administrator":
           frappe.throw("Administrator cannot participate in challenges.")

        roles = frappe.get_roles(user)

        if "Evaluator" in roles:
           frappe.throw("Evaluators cannot participate in challenges.")

        if "Participant" not in roles:
            frappe.throw("Only Participants can submit challenges.")

        participant = frappe.db.get_value(
           "Participant",
            {"user": user},
            "name"
        )

        if not participant:
            frappe.throw(
                "Participant profile not found for the logged-in user."
            )

        self.participant = participant

    def set_defaults(self):

        if self.is_new():

            if not self.submitted_on:
                self.submitted_on = now_datetime()

            if not self.stage:
                self.stage = "Submitted"

            if not self.result_status:
                self.result_status = "Pending"

            if self.total_score is None:
                self.total_score = 0

    def validate_participant(self):

        if not self.participant:
            frappe.throw("Participant is required.")

        if not frappe.db.exists("Participant", self.participant):
            frappe.throw("Selected Participant does not exist.")

    def validate_challenge(self):

        if not self.challenge:
            frappe.throw("Please select a Challenge.")

        if not frappe.db.exists("Challenge", self.challenge):
            frappe.throw("Challenge does not exist.")

        challenge = frappe.get_doc(
            "Challenge",
            self.challenge
        )

        if not challenge.questions:
            frappe.throw(
                "This challenge does not contain any questions."
            )

        today = getdate()
        start_date = getdate(challenge.start_date)
        end_date = getdate(challenge.end_date)

        if challenge.status != "Open":
            frappe.throw("This challenge is not open.")

        if challenge.status == "Published":
            frappe.throw("This challenge result is Published.")

        if today < start_date:
            frappe.throw("This challenge has not started yet.")

        if today > end_date:
            frappe.throw("This challenge has already ended.")

    def prevent_duplicate_submission(self):

        if not self.is_new():
            return

        exists = frappe.db.exists(
            "Participant Submission",
            {
                "participant": self.participant,
                "challenge": self.challenge
            }
        )

        if exists:
            frappe.throw(
                "You have already submitted this challenge."
            )

    def validate_answers(self):

        if not self.answers:
            frappe.throw(
                "The selected challenge contains no questions."
            )

        for row_number, row in enumerate(self.answers, start=1):

            if not row.question:
                frappe.throw(
                    f"Question is missing in row {row_number}."
                )

            if row.answer is None:
                row.answer = ""

    def validate_marks(self):

        roles = frappe.get_roles(frappe.session.user)

        for row_number, row in enumerate(self.answers, start=1):

            if "Administrator" in roles:

                if row.mark not in (None, 0):
                    frappe.throw(
                        "Administrator cannot modify marks."
                    )

            if "Participant" in roles:

                if row.mark not in (None, 0):
                    frappe.throw(
                        "Participants cannot modify marks."
                    )

            if row.mark is not None:

                if row.mark < 0:
                    frappe.throw(
                        f"Negative marks are not allowed in row {row_number}."
                    )

    def validate_answer_changes(self):

        if self.is_new():
            return

        old_doc = self.get_doc_before_save()

        if not old_doc:
            return

        if old_doc.challenge != self.challenge:
            frappe.throw(
                "Challenge cannot be changed."
            )

        roles = frappe.get_roles(frappe.session.user)

        if "Participant" in roles:

            if old_doc.stage != "Submitted":

                for old_row, new_row in zip(old_doc.answers, self.answers):

                    if (old_row.answer or "") != (new_row.answer or ""):
                       frappe.throw(
                           "Answers cannot be modified after evaluation has started."
                       )

            return

        if (
           "Evaluator" in roles
            or "System Manager" in roles
            or frappe.session.user == "Administrator"
            ):

            if len(old_doc.answers) != len(self.answers):
                frappe.throw(
                    "Questions cannot be added or removed."
                )

            for old_row, new_row in zip(old_doc.answers, self.answers):

                if (old_row.answer or "") != (new_row.answer or ""):

                    frappe.throw(
                       "Participant answers cannot be modified."
                   )

                if (old_row.question or "") != (new_row.question or ""):
                    frappe.throw(
                        "Questions cannot be modified."
                    )

        if old_doc.participant != self.participant:
            frappe.throw(
                "Participant cannot be changed."
            )

    def calculate_total_score(self):

        self.total_score = sum(
            (row.mark or 0)
            for row in self.answers
        )

        total_marks = frappe.db.get_value(
            "Challenge",
            self.challenge,
            "total_marks"
        )
        
        if self.total_score > total_marks:
            frappe.throw(
                f"Total Scored Marks can not be higher than Total Marks. Total Marks: {total_marks}"
            )

    def calculate_result(self):

        if self.stage != "Completed":
            self.result_status = "Pending"
            return

        challenge = frappe.get_doc(
            "Challenge",
            self.challenge
        )

        if challenge.total_marks <= 0:
            self.result_status = "Pending"
            return

        percentage = (
            self.total_score / challenge.total_marks
        ) * 100

        if percentage >= 50:
            self.result_status = "Pass"
        else:
            self.result_status = "Fail"

    def update_stage(self):

        if self.stage == "Released":
            return

        total_questions = len(self.answers)

        if total_questions == 0:
            self.stage = "Submitted"
            return

        marked_questions = 0

        for row in self.answers:

            if row.mark is not None:
                marked_questions += 1

        if marked_questions == 0:

            self.stage = "Submitted"

        elif marked_questions < total_questions:

            self.stage = "Under Evaluation"

        else:

            self.stage = "Completed"

    def update_assignment_status(self):

        assignment_name = frappe.db.get_value(
            "Evaluation Assignment",
            {
                "submission": self.name
            },
            "name"
        )

        if not assignment_name:
            return

        assignment = frappe.get_doc(
            "Evaluation Assignment",
            assignment_name
        )

        new_status = assignment.status

        if self.stage == "Submitted":
            new_status = "Assigned"

        elif self.stage == "Under Evaluation":
            new_status = "In Progress"

        elif self.stage == "Completed":
            new_status = "Completed"

            if not assignment.evaluation_time:
                assignment.evaluation_time = now_datetime()

        if assignment.status != new_status:

            assignment.db_set(
                "status",
                new_status,
                update_modified=False
            )

        if (
            new_status == "Completed"
            and assignment.evaluation_time
        ):
            assignment.db_set(
                "evaluation_time",
                assignment.evaluation_time,
                update_modified=False
            )

@frappe.whitelist()
def get_challenge_questions(challenge):

    if not challenge:
        return []

    challenge = frappe.get_doc(
        "Challenge",
        challenge
    )

    return [
        {
            "question": row.question,
            "mm" : row.maximum_marks
        }
        for row in challenge.questions
    ]
