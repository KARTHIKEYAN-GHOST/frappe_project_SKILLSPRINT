# Copyright (c) 2026, Karthikeyan and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today


class Challenge(Document):

    def validate(self):

        self.validate_dates()
        self.calculate_total_marks()
        self.validate_publish()
        self.update_status()

    def validate_dates(self):

        if not self.start_date or not self.end_date:
            return

        if getdate(self.start_date) > getdate(self.end_date):
            frappe.throw("Start Date cannot be after End Date.")

    def calculate_total_marks(self):

        self.total_marks = sum(row.maximum_marks or 0 for row in self.questions)

    def validate_publish(self):

        if self.status != "Published":
            return

        submissions = frappe.get_all("Participant Submission", filters={"challenge": self.name}, fields=["name", "stage"])

        if not submissions:
            frappe.throw("This challenge has no submissions. It cannot be published.")

        incomplete = [
            s.name
            for s in submissions
            if s.stage != "Completed"
        ]

        if incomplete:
            frappe.throw("Results cannot be published because all submissions have not been evaluated yet.")

    def update_status(self):

        if self.status == "Published":
            return

        if not self.start_date or not self.end_date:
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