import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class LaporanProduksiCK4C(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 baris produksi merek wajib diisi pada CK-4C."))

        if not self.nppbkc and frappe.db.exists("DocType", "Sigaret Settings"):
            settings = frappe.get_cached_doc("Sigaret Settings")
            self.nppbkc = settings.get("nppbkc")
            self.kppbc = self.kppbc or settings.get("kppbc")

        total_batang = 0.0
        total_bungkus = 0.0
        total_nilai = 0.0
        for row in self.items:
            row.nilai_cukai = round(flt(row.total_batang) * flt(row.tarif_per_batang), 2)
            total_batang += flt(row.total_batang)
            total_bungkus += flt(row.total_bungkus)
            total_nilai += flt(row.nilai_cukai)

        self.total_batang = round(total_batang, 2)
        self.total_bungkus = round(total_bungkus, 4)
        self.total_nilai_cukai = round(total_nilai, 2)

    @frappe.whitelist()
    def tarik_data_produksi(self):
        from sigaret_erp.api import tarik_ringkasan_ck4c

        self.set("items", [])
        rows = tarik_ringkasan_ck4c(int(self.bulan), int(self.tahun))
        for r in rows:
            self.append("items", r)
        self.validate()
        return len(rows)
