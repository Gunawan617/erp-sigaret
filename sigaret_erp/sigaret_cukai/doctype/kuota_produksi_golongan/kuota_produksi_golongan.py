import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class KuotaProduksiGolongan(Document):
    def validate(self):
        if flt(self.batas_min_batang) < 0 or flt(self.batas_max_batang) < 0:
            frappe.throw(_("Batas minimum dan maksimum kuota tidak boleh negatif."))
        if flt(self.batas_max_batang) > 0 and flt(self.batas_min_batang) > flt(self.batas_max_batang):
            frappe.throw(_("Batas minimum tidak boleh lebih besar dari batas maksimum."))
