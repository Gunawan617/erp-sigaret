import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class TarifCukai(Document):
    def validate(self):
        if flt(self.tarif_per_batang) < 0:
            frappe.throw(_("Tarif cukai per batang tidak boleh negatif."))
        if flt(self.ppn_ht_persen) < 0 or flt(self.ppn_ht_persen) > 100:
            frappe.throw(_("Persentase PPN HT harus berada antara 0 dan 100."))
