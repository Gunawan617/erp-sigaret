import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class NotaPenjualanCanvas(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 item penjualan wajib diisi."))
        total = 0.0
        for row in self.items:
            row.subtotal = round(max(flt(row.qty_slop) * flt(row.harga_per_slop) - flt(row.diskon_rp), 0.0), 2)
            total += row.subtotal
        self.total_tagihan = round(total, 2)
        if flt(self.jumlah_dibayar) > self.total_tagihan:
            frappe.throw(_("Jumlah dibayar tidak boleh melebihi total tagihan."))
        self.sisa_piutang = round(self.total_tagihan - flt(self.jumlah_dibayar), 2)
        if self.sisa_piutang <= 0:
            self.status_bayar = "Lunas"
        elif flt(self.jumlah_dibayar) > 0:
            self.status_bayar = "Sebagian"
        else:
            self.status_bayar = "Belum Lunas"
