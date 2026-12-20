import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_susut_blending


class RacikanBlending(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 bahan baku wajib diisi pada komposisi blending."))

        total_masuk = 0.0
        for row in self.items:
            if flt(row.berat_kg) <= 0:
                frappe.throw(_("Baris {0}: Berat dipakai harus lebih dari 0.").format(row.idx))
            total_masuk += flt(row.berat_kg)

        self.total_berat_masuk_kg = round(total_masuk, 4)

        try:
            hasil = calculate_susut_blending(self.total_berat_masuk_kg, self.total_berat_keluar_kg)
        except ValueError as exc:
            frappe.throw(str(exc))

        self.susut_kg = hasil["susut_kg"]
        self.susut_persen = hasil["susut_persen"]
        self.yield_persen = hasil["yield_persen"]

    def on_submit(self):
        settings = frappe.get_cached_doc("Sigaret Settings") if frappe.db.exists("DocType", "Sigaret Settings") else None
        if settings and settings.get("auto_buat_stock_entry") and self.item_hasil and self.gudang_wip_tujuan:
            self._create_repack_stock_entry()

    def on_cancel(self):
        if self.stock_entry_ref and frappe.db.exists("Stock Entry", self.stock_entry_ref):
            se = frappe.get_doc("Stock Entry", self.stock_entry_ref)
            if se.docstatus == 1:
                se.cancel()

    def _create_repack_stock_entry(self):
        se = frappe.new_doc("Stock Entry")
        se.stock_entry_type = "Repack"
        se.posting_date = self.tanggal
        se.remarks = f"Auto dari Racikan Blending {self.name} (Batch: {self.kode_batch_hasil})"
        for row in self.items:
            s_wh = row.gudang_asal or self.gudang_asal_default
            if s_wh:
                se.append("items", {"item_code": row.item_code, "qty": flt(row.berat_kg), "s_warehouse": s_wh})
        se.append(
            "items",
            {
                "item_code": self.item_hasil,
                "qty": flt(self.total_berat_keluar_kg),
                "t_warehouse": self.gudang_wip_tujuan,
            },
        )
        se.insert(ignore_permissions=True)
        se.submit()
        self.db_set("stock_entry_ref", se.name)
