import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_nilai_cukai, calculate_pita_cukai_from_keping


class PemesananPitaCukaiCK1(Document):
    def validate(self):
        if not self.items:
            frappe.throw(_("Minimal 1 rincian pita cukai wajib diisi."))

        total_keping = 0.0
        total_cukai = 0.0
        total_ppn = 0.0

        for row in self.items:
            if flt(row.qty_keping) <= 0:
                frappe.throw(_("Baris {0}: Qty keping harus lebih dari 0.").format(row.idx))
            stok = frappe.get_doc("Stok Pita Cukai", row.stok_pita_cukai)
            conv = calculate_pita_cukai_from_keping(
                flt(row.qty_keping),
                int(stok.keping_per_lembar or 120),
                int(stok.isi_kemasan or 12),
            )
            cukai = calculate_nilai_cukai(
                qty_batang=conv["qty_batang"],
                tarif_per_batang=flt(stok.tarif_per_batang),
                ppn_ht_persen=9.9,
                hje_per_bungkus=flt(stok.hje_per_bungkus),
                isi_per_bungkus=int(stok.isi_kemasan or 12),
            )
            row.qty_lembar = conv["qty_lembar"]
            row.qty_batang = conv["qty_batang"]
            row.tarif_per_batang = flt(stok.tarif_per_batang)
            row.nilai_cukai = cukai["nilai_cukai"]
            row.nilai_ppn_ht = cukai["nilai_ppn_ht"]

            total_keping += flt(row.qty_keping)
            total_cukai += flt(row.nilai_cukai)
            total_ppn += flt(row.nilai_ppn_ht)

        self.total_keping = round(total_keping, 2)
        self.total_nilai_cukai = round(total_cukai, 2)
        self.total_ppn_ht = round(total_ppn, 2)
        self.total_bayar = round(total_cukai + total_ppn, 2)

    def on_submit(self):
        if self.status_ck1 == "Diterima":
            self._post_penerimaan_mutasi()

    def on_cancel(self):
        mutasi_list = frappe.get_all(
            "Mutasi Pita Cukai",
            filters={"referensi_dokumen": self.name, "docstatus": 1},
            pluck="name",
        )
        for m_name in mutasi_list:
            frappe.get_doc("Mutasi Pita Cukai", m_name).cancel()

    @frappe.whitelist()
    def konfirmasi_terima_pita(self):
        if self.docstatus != 1:
            frappe.throw(_("CK-1 harus disubmit terlebih dahulu sebelum konfirmasi penerimaan pita."))
        existing = frappe.db.exists("Mutasi Pita Cukai", {"referensi_dokumen": self.name, "docstatus": 1})
        if existing:
            frappe.throw(_("Penerimaan pita untuk CK-1 ini sudah pernah dicatat ({0}).").format(existing))
        self.db_set("status_ck1", "Diterima")
        self._post_penerimaan_mutasi()
        return True

    def _post_penerimaan_mutasi(self):
        for row in self.items:
            mut = frappe.new_doc("Mutasi Pita Cukai")
            mut.tanggal = self.tanggal_ck1
            mut.jenis_transaksi = "Terima dari KPPBC"
            mut.stok_pita_cukai = row.stok_pita_cukai
            mut.referensi_dokumen = self.name
            mut.qty_keping = flt(row.qty_keping)
            mut.keterangan = f"Penerimaan CK-1 {self.no_ck1 or self.name}"
            mut.insert(ignore_permissions=True)
            mut.submit()
