import frappe
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_downtime_oee


class LogDowntimeMesin(Document):
    def validate(self):
        ideal_rate = flt(frappe.db.get_value("Mesin Produksi", self.mesin, "kapasitas_batang_per_menit"))
        try:
            res = calculate_downtime_oee(
                waktu_rencana_menit=self.waktu_rencana_menit,
                downtime_menit=self.downtime_menit,
                output_aktual_batang=self.output_aktual_batang,
                kapasitas_ideal_per_menit=ideal_rate,
                output_reject_batang=self.output_reject_batang,
            )
        except ValueError as exc:
            frappe.throw(str(exc))

        self.run_time_menit = res["run_time_menit"]
        self.availability_persen = res["availability_persen"]
        self.performance_persen = res["performance_persen"]
        self.quality_persen = res["quality_persen"]
        self.oee_persen = res["oee_persen"]
