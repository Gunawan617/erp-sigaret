import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_regu_borongan_split, calculate_upah_borongan


class LogKerjaReguBorongan(Document):
    def validate(self):
        upah = calculate_upah_borongan(
            hasil_qty=self.hasil_qty_regu,
            reject_qty=self.reject_qty_regu,
            tarif_per_satuan=self.tarif_per_satuan,
            satuan_hitung=self.satuan_hitung,
        )
        self.total_upah_regu = upah["upah_bersih"]

        regu = frappe.get_doc("Regu Borongan", self.regu_borongan)
        if not regu.anggota:
            frappe.throw(_("Regu Borongan tidak memiliki anggota."))
        weights = [flt(a.bobot_persen) for a in regu.anggota]
        shares = calculate_regu_borongan_split(self.total_upah_regu, weights)

        self.set("pembagian_anggota", [])
        for idx, member in enumerate(regu.anggota):
            self.append(
                "pembagian_anggota",
                {
                    "employee": member.employee,
                    "nama_karyawan": member.nama_karyawan,
                    "peran": member.peran,
                    "bobot_persen": member.bobot_persen,
                    "bagian_upah": shares[idx],
                },
            )
