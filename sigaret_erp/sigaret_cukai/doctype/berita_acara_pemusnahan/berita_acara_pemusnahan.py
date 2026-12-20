import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class BeritaAcaraPemusnahan(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 item wajib diisi pada Berita Acara Pemusnahan."))
        total = 0.0
        for row in self.items:
            if flt(row.qty) <= 0:
                frappe.throw(_("Baris {0}: Qty harus lebih dari 0.").format(row.idx))
            total += flt(row.nilai_estimasi)
        self.total_nilai_estimasi = round(total, 2)

    def on_submit(self):
        for row in self.items:
            if row.jenis_objek == "Pita Cukai Rusak" and row.stok_pita_cukai and row.satuan == "Keping":
                mut = frappe.new_doc("Mutasi Pita Cukai")
                mut.tanggal = self.tanggal_pemusnahan
                mut.jenis_transaksi = "Pemusnahan"
                mut.stok_pita_cukai = row.stok_pita_cukai
                mut.merek_sigaret = row.merek_sigaret
                mut.referensi_dokumen = self.name
                mut.no_berita_acara = self.no_berita_acara
                mut.qty_keping = flt(row.qty)
                mut.keterangan = f"Auto Pemusnahan BA {self.no_berita_acara or self.name}"
                mut.insert(ignore_permissions=True)
                mut.submit()

    def on_cancel(self):
        for m_name in frappe.get_all(
            "Mutasi Pita Cukai", filters={"referensi_dokumen": self.name, "docstatus": 1}, pluck="name"
        ):
            frappe.get_doc("Mutasi Pita Cukai", m_name).cancel()
