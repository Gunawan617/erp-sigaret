import frappe
from frappe.model.document import Document
from frappe.utils import flt


class WorkOrderPerawatan(Document):
    def validate(self):
        total_sp = 0.0
        for row in self.spareparts or []:
            row.subtotal = round(flt(row.qty) * flt(row.biaya_satuan), 2)
            total_sp += row.subtotal
        self.total_biaya_sparepart = round(total_sp, 2)
        self.total_biaya = round(total_sp + flt(self.biaya_jasa), 2)

    def on_submit(self):
        if self.status_wo == "Selesai" and self.tanggal_selesai:
            frappe.db.set_value("Mesin Produksi", self.mesin, "tanggal_servis_terakhir", self.tanggal_selesai)
