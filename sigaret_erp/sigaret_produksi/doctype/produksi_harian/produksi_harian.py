import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import (
    calculate_efisiensi_produksi,
    convert_batang_to_units,
    validate_pita_merek_compatibility,
)


class ProduksiHarian(Document):
    def validate(self):
        if flt(self.hasil_baik_batang) < 0 or flt(self.reject_batang) < 0 or flt(self.target_batang) < 0:
            frappe.throw(_("Target, hasil baik, dan reject tidak boleh negatif."))

        merek = frappe.get_doc("Master Merek Sigaret", self.merek_sigaret)
        conv = convert_batang_to_units(
            self.hasil_baik_batang,
            merek.isi_per_bungkus or 12,
            merek.bungkus_per_slop or 10,
            merek.slop_per_bal or 20,
        )
        self.hasil_bungkus = conv.bungkus
        self.hasil_slop = conv.slop
        self.hasil_bal = conv.bal

        eff = calculate_efisiensi_produksi(self.target_batang, self.hasil_baik_batang, self.reject_batang)
        self.pencapaian_persen = eff["pencapaian_persen"]
        self.reject_persen = eff["reject_persen"]

        for row in self.pemakaian_pita_cukai or []:
            pita = frappe.get_doc("Stok Pita Cukai", row.stok_pita_cukai)
            mismatches = validate_pita_merek_compatibility(
                pita_jenis=pita.jenis_sigaret,
                pita_golongan=pita.golongan,
                pita_isi_kemasan=int(pita.isi_kemasan or 0),
                merek_jenis=merek.jenis_sigaret,
                merek_golongan=merek.golongan,
                merek_isi_per_bungkus=int(merek.isi_per_bungkus or 0),
            )
            if mismatches:
                frappe.throw(
                    _("Baris pita cukai {0} tidak sesuai dengan merek {1}: {2}").format(
                        row.idx, self.merek_sigaret, " ".join(mismatches)
                    )
                )
            isi = flt(pita.isi_kemasan or merek.isi_per_bungkus or 12)
            row.qty_batang_tertutup = round(flt(row.qty_keping_dipakai) * isi, 2)

    def on_submit(self):
        self._post_mutasi_pita_cukai()
        settings = frappe.get_cached_doc("Sigaret Settings") if frappe.db.exists("DocType", "Sigaret Settings") else None
        if settings and settings.get("auto_buat_stock_entry"):
            self._create_manufacture_stock_entry(settings)

    def on_cancel(self):
        # Rollback seluruh Mutasi Pita Cukai otomatis yang berasal dari dokumen ini
        mutasi_list = frappe.get_all(
            "Mutasi Pita Cukai",
            filters={"referensi_dokumen": self.name, "docstatus": 1},
            pluck="name",
        )
        for m_name in mutasi_list:
            frappe.get_doc("Mutasi Pita Cukai", m_name).cancel()

        # Rollback Stock Entry jika sebelumnya dibuat otomatis
        if self.stock_entry_ref and frappe.db.exists("Stock Entry", self.stock_entry_ref):
            se = frappe.get_doc("Stock Entry", self.stock_entry_ref)
            if se.docstatus == 1:
                se.cancel()

    def _post_mutasi_pita_cukai(self):
        for row in self.pemakaian_pita_cukai or []:
            if flt(row.qty_keping_dipakai) > 0:
                self._create_mutasi_row(row.stok_pita_cukai, "Dipakai Produksi", flt(row.qty_keping_dipakai))
            if flt(row.qty_keping_rusak) > 0:
                self._create_mutasi_row(row.stok_pita_cukai, "Rusak/Sobek", flt(row.qty_keping_rusak))

    def _create_mutasi_row(self, stok_pita_name: str, jenis_transaksi: str, qty_keping: float):
        mut = frappe.new_doc("Mutasi Pita Cukai")
        mut.tanggal = self.tanggal
        mut.jenis_transaksi = jenis_transaksi
        mut.stok_pita_cukai = stok_pita_name
        mut.merek_sigaret = self.merek_sigaret
        mut.referensi_dokumen = self.name
        mut.qty_keping = qty_keping
        mut.keterangan = f"Auto dari Produksi Harian {self.name} ({self.shift})"
        mut.insert(ignore_permissions=True)
        mut.submit()

    def _create_manufacture_stock_entry(self, settings):
        """Buat Stock Entry Manufacture untuk potong stok kemasan/bahan & tambah barang jadi."""
        merek = frappe.get_doc("Master Merek Sigaret", self.merek_sigaret)
        target_wh = self.gudang_barang_jadi or settings.get("gudang_barang_jadi")
        if not merek.item_code or not target_wh or flt(self.hasil_bungkus) <= 0:
            return

        se = frappe.new_doc("Stock Entry")
        se.stock_entry_type = "Manufacture"
        se.posting_date = self.tanggal
        se.remarks = f"Auto Manufacture dari Produksi Harian {self.name} ({self.shift})"

        default_kemasan_wh = settings.get("gudang_kemasan")
        for row in self.bahan_kemasan or []:
            s_wh = row.gudang_asal or default_kemasan_wh
            if s_wh and flt(row.qty_dipakai) > 0:
                se.append(
                    "items",
                    {
                        "item_code": row.item_code,
                        "qty": flt(row.qty_dipakai),
                        "s_warehouse": s_wh,
                    },
                )

        if not se.items:
            return

        se.append(
            "items",
            {
                "item_code": merek.item_code,
                "qty": flt(self.hasil_bungkus),
                "t_warehouse": target_wh,
                "is_finished_item": 1,
            },
        )
        se.insert(ignore_permissions=True)
        se.submit()
        self.db_set("stock_entry_ref", se.name)
