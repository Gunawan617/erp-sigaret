import frappe
from frappe.model.document import Document
from frappe.utils import flt


class InspeksiQCSigaret(Document):
    def validate(self):
        if flt(self.kadar_air_persen) < 0 or flt(self.kadar_air_persen) > 100:
            frappe.throw("Kadar air harus antara 0 dan 100%.")
        if (self.jumlah_sampel_batang or 0) <= 0:
            frappe.throw("Jumlah sampel harus lebih dari 0.")
