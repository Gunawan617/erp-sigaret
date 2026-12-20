import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ReguBorongan(Document):
    def validate(self):
        if not self.anggota:
            frappe.throw(_("Minimal 1 anggota wajib diisi pada Regu Borongan."))
        total_bobot = sum(flt(r.bobot_persen) for r in self.anggota)
        if total_bobot <= 0:
            frappe.throw(_("Total bobot pembagian harus lebih dari 0%."))
