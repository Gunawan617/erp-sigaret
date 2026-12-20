import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class KasbonPekerja(Document):
    def validate(self):
        if flt(self.jumlah_kasbon) <= 0:
            frappe.throw(_("Jumlah kasbon harus lebih dari 0."))
        if flt(self.potongan_per_periode) < 0:
            frappe.throw(_("Cicilan per periode tidak boleh negatif."))
        if flt(self.jumlah_terbayar) > flt(self.jumlah_kasbon):
            frappe.throw(_("Jumlah terbayar tidak boleh melebihi jumlah kasbon."))

        self.sisa_kasbon = round(flt(self.jumlah_kasbon) - flt(self.jumlah_terbayar), 2)
        if self.sisa_kasbon <= 0:
            self.status_lunas = "Lunas"
        elif flt(self.jumlah_terbayar) > 0:
            self.status_lunas = "Sebagian"
        else:
            self.status_lunas = "Belum Lunas"
