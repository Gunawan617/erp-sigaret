import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class TarifBorongan(Document):
    def validate(self):
        if flt(self.tarif_per_satuan) < 0 or flt(self.potongan_reject_per_satuan) < 0:
            frappe.throw(_("Tarif borongan dan potongan reject tidak boleh negatif."))
