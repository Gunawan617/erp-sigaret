import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_pita_cukai_from_keping


class PengembalianPitaCK2CK3(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 baris pita cukai wajib diisi."))

        total_keping = 0.0
        total_nilai = 0.0
        for row in self.items:
            if flt(row.qty_keping) <= 0:
                frappe.throw(_("Baris {0}: Qty keping harus lebih dari 0.").format(row.idx))
            stok = frappe.get_doc("Stok Pita Cukai", row.stok_pita_cukai)
            conv = calculate_pita_cukai_from_keping(
                flt(row.qty_keping), int(stok.keping_per_lembar or 120), int(stok.isi_kemasan or 12)
            )
            row.qty_lembar = conv["qty_lembar"]
            row.nilai_pengembalian = round(conv["qty_batang"] * flt(stok.tarif_per_batang), 2)
            total_keping += flt(row.qty_keping)
            total_nilai += row.nilai_pengembalian

        self.total_keping = round(total_keping, 2)
        self.total_nilai_cukai = round(total_nilai, 2)

    def on_submit(self):
        for row in self.items:
            mut = frappe.new_doc("Mutasi Pita Cukai")
            mut.tanggal = self.tanggal
            mut.jenis_transaksi = "Retur ke KPPBC"
            mut.stok_pita_cukai = row.stok_pita_cukai
            mut.referensi_dokumen = self.name
            mut.no_berita_acara = self.no_berita_acara
            mut.qty_keping = flt(row.qty_keping)
            mut.keterangan = f"Auto dari {self.jenis_dokumen} {self.no_dokumen or self.name}"
            mut.insert(ignore_permissions=True)
            mut.submit()

    def on_cancel(self):
        for m_name in frappe.get_all(
            "Mutasi Pita Cukai", filters={"referensi_dokumen": self.name, "docstatus": 1}, pluck="name"
        ):
            frappe.get_doc("Mutasi Pita Cukai", m_name).cancel()
