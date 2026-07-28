# Copyright (c) 2026, Karthikeyan and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today


class Challenge(Document):

	def validate(self):

		self.validate_dates()

		self.calculate_total_marks()

		self.update_status()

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

		current = getdate(today())
		start = getdate(self.start_date)
		end = getdate(self.end_date)

		if current < start:
			self.status = "Draft"

		elif start <= current <= end:
			self.status = "Open"

		else:
			self.status = "Closed"
 