import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_rekonsiliasi_mandor


class TembakauTurunMandor(Document):
    def validate(self):
        if flt(self.ambri_sisa_lbr) > flt(self.ambri_turun_lbr):
            frappe.throw(_("Jumlah ambri sisa tidak boleh melebihi ambri turun."))

        try:
            res = calculate_rekonsiliasi_mandor(
                berat_turun_kg=self.berat_tembakau_turun_kg,
                berat_sisa_kg=self.berat_tembakau_sisa_kg,
                standar_gram_per_batang=self.standar_gram_per_batang,
                hasil_batang_aktual=self.hasil_batang_aktual,
                toleransi_persen=self.toleransi_persen or 2.0,
            )
        except ValueError as exc:
            frappe.throw(str(exc))

        self.tembakau_terpakai_kg = res["tembakau_terpakai_kg"]
        self.estimasi_hasil_batang = res["estimasi_hasil_batang"]
        self.selisih_batang = res["selisih_batang"]
        self.selisih_persen = res["selisih_persen"]
        self.status_rekonsiliasi = res["status_rekonsiliasi"]
