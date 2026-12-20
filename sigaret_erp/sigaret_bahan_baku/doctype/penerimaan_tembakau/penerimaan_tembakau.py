import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_netto_berat


class PenerimaanTembakau(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 baris bahan baku wajib diisi."))

        total_netto = 0.0
        total_nilai = 0.0
        for row in self.items:
            try:
                netto = calculate_netto_berat(row.bruto_kg, row.tara_kg)
            except ValueError as exc:
                frappe.throw(_("Baris {0}: {1}").format(row.idx, str(exc)))
            row.netto_kg = netto
            row.subtotal = round(netto * flt(row.harga_per_kg), 2)
            total_netto += netto
            total_nilai += row.subtotal

        self.total_netto_kg = round(total_netto, 4)
        self.total_nilai = round(total_nilai, 2)

    def on_submit(self):
        settings = frappe.get_cached_doc("Sigaret Settings") if frappe.db.exists("DocType", "Sigaret Settings") else None
        if settings and settings.get("auto_buat_stock_entry") and self.status_qc != "Ditolak":
            self._create_material_receipt()

    def on_cancel(self):
        if self.stock_entry_ref and frappe.db.exists("Stock Entry", self.stock_entry_ref):
            se = frappe.get_doc("Stock Entry", self.stock_entry_ref)
            if se.docstatus == 1:
                se.cancel()

    def _create_material_receipt(self):
        se = frappe.new_doc("Stock Entry")
        se.stock_entry_type = "Material Receipt"
        se.posting_date = self.tanggal_terima
        se.remarks = f"Auto dari Penerimaan Tembakau {self.name} (SJ: {self.no_surat_jalan or '-'})"
        for row in self.items:
            se.append(
                "items",
                {
                    "item_code": row.item_code,
                    "qty": flt(row.netto_kg),
                    "basic_rate": flt(row.harga_per_kg),
                    "t_warehouse": self.gudang_tujuan,
                },
            )
        se.insert(ignore_permissions=True)
        se.submit()
        self.db_set("stock_entry_ref", se.name)
