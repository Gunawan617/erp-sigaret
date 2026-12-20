import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_pita_cukai_from_keping


class StokPitaCukai(Document):
    def validate(self):
        if (self.isi_kemasan or 0) <= 0 or (self.keping_per_lembar or 0) <= 0:
            frappe.throw(_("Isi kemasan dan keping per lembar harus lebih dari 0."))
        self.recalculate_derived()

    def recalculate_derived(self):
        conv = calculate_pita_cukai_from_keping(
            flt(self.saldo_keping),
            int(self.keping_per_lembar or 120),
            int(self.isi_kemasan or 12),
        )
        self.saldo_lembar = conv["qty_lembar"]
        self.saldo_batang = conv["qty_batang"]
        self.saldo_nilai_cukai = round(flt(self.saldo_batang) * flt(self.tarif_per_batang), 2)
