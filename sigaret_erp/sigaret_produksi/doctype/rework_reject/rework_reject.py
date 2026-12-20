import frappe
from frappe.model.document import Document

from sigaret_erp.utils.calculations import calculate_rework_yield


class ReworkReject(Document):
    def validate(self):
        try:
            res = calculate_rework_yield(self.berat_reject_masuk_kg, self.berat_cut_filler_kg)
        except ValueError as exc:
            frappe.throw(str(exc))
        self.waste_kg = res["waste_kg"]
        self.yield_persen = res["yield_persen"]
