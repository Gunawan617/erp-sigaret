import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import convert_batang_to_units


class DokumenCukaiCK5(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 baris BKC wajib diisi pada dokumen CK-5."))

        total_batang = 0.0
        total_cukai = 0.0
        for row in self.items:
            if flt(row.qty_batang) <= 0:
                frappe.throw(_("Baris {0}: Qty batang harus lebih dari 0.").format(row.idx))
            merek = frappe.get_doc("Master Merek Sigaret", row.merek_sigaret)
            conv = convert_batang_to_units(
                flt(row.qty_batang),
                merek.isi_per_bungkus or 12,
                merek.bungkus_per_slop or 10,
                merek.slop_per_bal or 20,
            )
            row.qty_bungkus = conv.bungkus
            row.qty_bal = conv.bal
            row.nilai_cukai = round(flt(row.qty_batang) * flt(merek.tarif_cukai_per_batang), 2)
            total_batang += flt(row.qty_batang)
            total_cukai += row.nilai_cukai

        self.total_batang = round(total_batang, 2)
        self.total_nilai_cukai = round(total_cukai, 2)
