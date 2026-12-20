import frappe
from frappe import _
from frappe.model.document import Document

from sigaret_erp.utils.validators import is_valid_nppbkc


class SigaretSettings(Document):
    def validate(self):
        if self.nppbkc and not is_valid_nppbkc(self.nppbkc):
            frappe.throw(_("Format NPPBKC tidak valid: {0}").format(self.nppbkc))
        if (self.batas_peringatan_pita_keping or 0) < 0:
            frappe.throw(_("Batas peringatan stok pita cukai tidak boleh negatif."))
