# Copyright (c) 2026, Karthikeyan and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today
from skillsprint.utils.notification import create_result_notifications


class Challenge(Document):

    def validate(self):

        self.validate_dates()
        self.calculate_total_marks()
        self.update_status()
        self.validate_publish()

    def on_update(self):

        if (self.status == "Published"):
            frappe.throw(
                "The Challenge is already published. So, Modification is not allowed."
            )

        if (self.status == "Published" and self.has_value_changed("status")):
            create_result_notifications(self)
    
    def validate_dates(self):

        if not self.start_date or not self.end_date:
            return

        if getdate(self.start_date) > getdate(self.end_date):
            frappe.throw("Start Date cannot be after End Date.")

    def calculate_total_marks(self):

        self.total_marks = sum(
            row.maximum_marks or 0
            for row in self.questions
        )

    def update_status(self):

        if not self.start_date or not self.end_date:
            return

        if self.status == "Published":
            return

        current = getdate(today())
        start = getdate(self.start_date)
        end = getdate(self.end_date)

        if current < start:

            self.status = "Draft"

        elif start <= current <= end:

            self.status = "Open"

        else:

            self.status = "Closed"

    def validate_publish(self):

        if self.status != "Published":
            return

        submissions = frappe.get_all(
            "Participant Submission",
            filters={
                "challenge": self.name
            },
            fields=["name", "stage"]
        )

        if not submissions:
            frappe.throw(
                "No submissions found for this challenge."
            )

        incomplete = [
            s.name
            for s in submissions
            if s.stage != "Completed"
        ]

        if incomplete:

            frappe.throw(
                "All submissions must be evaluated before publishing results."
            )