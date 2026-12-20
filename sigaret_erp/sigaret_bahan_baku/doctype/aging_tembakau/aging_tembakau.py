from datetime import datetime

import frappe
from frappe.model.document import Document

from sigaret_erp.utils.calculations import calculate_aging_loss


class AgingTembakau(Document):
    def validate(self):
        d1 = datetime.strptime(str(self.tanggal_masuk), "%Y-%m-%d").date()
        d2 = datetime.strptime(str(self.tanggal_cek), "%Y-%m-%d").date()
        if d2 < d1:
            frappe.throw("Tanggal pengecekan tidak boleh lebih awal dari tanggal masuk.")
        self.umur_hari = (d2 - d1).days
        try:
            res = calculate_aging_loss(self.berat_awal_kg, self.berat_akhir_kg, self.umur_hari)
        except ValueError as exc:
            frappe.throw(str(exc))
        self.susut_kg = res["susut_kg"]
        self.susut_persen = res["susut_persen"]
        self.susut_per_bulan_persen = res["susut_per_bulan_persen"]
