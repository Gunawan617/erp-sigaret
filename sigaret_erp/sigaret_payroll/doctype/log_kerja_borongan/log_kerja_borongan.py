import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_fee_mandor, calculate_upah_borongan


class LogKerjaBorongan(Document):
    def validate(self):
        if not self.details:
            frappe.throw(_("Minimal 1 pekerja borongan wajib diisi."))

        if self.tarif_borongan and not flt(self.tarif_per_satuan):
            tarif = frappe.get_doc("Tarif Borongan", self.tarif_borongan)
            self.satuan_hitung = tarif.satuan_hitung
            self.tarif_per_satuan = flt(tarif.tarif_per_satuan)
            self.potongan_reject_per_satuan = flt(tarif.potongan_reject_per_satuan)

        total_hasil = 0.0
        total_reject = 0.0
        total_upah = 0.0

        for row in self.details:
            try:
                hasil = calculate_upah_borongan(
                    hasil_qty=flt(row.hasil_qty),
                    reject_qty=flt(row.reject_qty),
                    tarif_per_satuan=flt(self.tarif_per_satuan),
                    satuan_hitung=self.satuan_hitung,
                    potongan_reject_per_satuan=flt(self.potongan_reject_per_satuan),
                )
            except ValueError as exc:
                frappe.throw(_("Baris {0}: {1}").format(row.idx, str(exc)))

            row.qty_dibayar = hasil["qty_dibayar"]
            row.upah_kotor = hasil["upah_kotor"]
            row.potongan_reject = hasil["potongan_reject"]
            row.upah_bersih = hasil["upah_bersih"]

            total_hasil += flt(row.hasil_qty)
            total_reject += flt(row.reject_qty)
            total_upah += flt(row.upah_bersih)

        self.total_hasil_qty = round(total_hasil, 4)
        self.total_reject_qty = round(total_reject, 4)
        self.total_upah_bersih = round(total_upah, 2)
        self.total_fee_mandor = calculate_fee_mandor(
            max(total_hasil - total_reject, 0.0),
            flt(self.fee_mandor_per_satuan),
            self.satuan_hitung,
        )
