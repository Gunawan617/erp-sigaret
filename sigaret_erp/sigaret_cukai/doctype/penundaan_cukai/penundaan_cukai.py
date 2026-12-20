import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class PenundaanCukai(Document):
    def validate(self):
        if flt(self.nilai_tagihan) < 0 or flt(self.jumlah_dibayar) < 0:
            frappe.throw(_("Nilai tagihan dan jumlah dibayar tidak boleh negatif."))
        if flt(self.jumlah_dibayar) > flt(self.nilai_tagihan):
            frappe.throw(_("Jumlah dibayar tidak boleh melebihi nilai tagihan."))
        if self.tanggal_jatuh_tempo and self.tanggal_pengajuan and str(self.tanggal_jatuh_tempo) < str(self.tanggal_pengajuan):
            frappe.throw(_("Tanggal jatuh tempo tidak boleh sebelum tanggal pengajuan."))

        self.sisa_tagihan = round(flt(self.nilai_tagihan) - flt(self.jumlah_dibayar), 2)
        if self.sisa_tagihan <= 0:
            self.status_pelunasan = "Lunas"
        elif flt(self.jumlah_dibayar) > 0:
            self.status_pelunasan = "Sebagian"
        else:
            self.status_pelunasan = "Belum Lunas"
