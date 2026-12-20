import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class MuatanCanvas(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 merek wajib diisi pada Muatan Canvas."))
        tot_muat = 0.0
        tot_sisa = 0.0
        for row in self.items:
            if flt(row.qty_slop_muat) <= 0:
                frappe.throw(_("Baris {0}: Qty muat harus lebih dari 0.").format(row.idx))
            if flt(row.qty_slop_terjual) > flt(row.qty_slop_muat):
                frappe.throw(_("Baris {0}: Qty terjual tidak boleh melebihi qty muat.").format(row.idx))
            row.qty_slop_sisa = round(flt(row.qty_slop_muat) - flt(row.qty_slop_terjual), 4)
            tot_muat += flt(row.qty_slop_muat)
            tot_sisa += row.qty_slop_sisa
        self.total_slop_muat = round(tot_muat, 4)
        self.total_slop_sisa = round(tot_sisa, 4)
