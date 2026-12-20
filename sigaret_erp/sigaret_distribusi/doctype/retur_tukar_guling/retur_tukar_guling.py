import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ReturTukarGuling(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 item retur wajib diisi."))
        self.total_bungkus_retur = round(sum(flt(r.qty_bungkus_retur) for r in self.items), 2)
        self.total_bungkus_ganti = round(sum(flt(r.qty_bungkus_ganti) for r in self.items), 2)
