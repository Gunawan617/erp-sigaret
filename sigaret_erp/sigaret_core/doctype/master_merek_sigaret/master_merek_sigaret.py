import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class MasterMerekSigaret(Document):
    def validate(self):
        if (self.isi_per_bungkus or 0) <= 0 or (self.bungkus_per_slop or 0) <= 0 or (self.slop_per_bal or 0) <= 0:
            frappe.throw(_("Konversi satuan (isi/bungkus, bungkus/slop, slop/bal) harus lebih dari 0."))
        if self.tarif_cukai_ref and not flt(self.tarif_cukai_per_batang):
            tarif = frappe.db.get_value(
                "Tarif Cukai", self.tarif_cukai_ref, ["tarif_per_batang", "ppn_ht_persen"], as_dict=True
            )
            if tarif:
                self.tarif_cukai_per_batang = flt(tarif.tarif_per_batang)
                if not flt(self.ppn_ht_persen):
                    self.ppn_ht_persen = flt(tarif.ppn_ht_persen)
        if flt(self.tarif_cukai_per_batang) < 0 or flt(self.hje_per_bungkus) < 0:
            frappe.throw(_("Tarif cukai dan HJE tidak boleh negatif."))
