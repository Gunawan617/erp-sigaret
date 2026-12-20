import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_pita_cukai_from_keping

TRANSAKSI_MASUK = {"Terima dari KPPBC", "Saldo Awal"}
TRANSAKSI_KELUAR = {"Dipakai Produksi", "Rusak/Sobek", "Retur ke KPPBC", "Pemusnahan"}


class MutasiPitaCukai(Document):
    def validate(self):
        if flt(self.qty_keping) <= 0:
            frappe.throw(_("Qty keping harus lebih dari 0."))

        stok = frappe.get_doc("Stok Pita Cukai", self.stok_pita_cukai)
        conv = calculate_pita_cukai_from_keping(
            flt(self.qty_keping),
            int(stok.keping_per_lembar or 120),
            int(stok.isi_kemasan or 12),
        )
        self.qty_lembar = conv["qty_lembar"]
        self.qty_batang = conv["qty_batang"]
        self.nilai_cukai = round(flt(self.qty_batang) * flt(stok.tarif_per_batang), 2)

        if self.jenis_transaksi in TRANSAKSI_KELUAR and flt(self.qty_keping) > flt(stok.saldo_keping):
            frappe.throw(
                _("Saldo pita cukai {0} tidak mencukupi. Saldo: {1} keping, dibutuhkan: {2} keping.").format(
                    self.stok_pita_cukai, stok.saldo_keping, self.qty_keping
                )
            )

    def on_submit(self):
        self._update_stok_saldo(direction=1)

    def on_cancel(self):
        self._update_stok_saldo(direction=-1)

    def _update_stok_saldo(self, direction: int):
        stok = frappe.get_doc("Stok Pita Cukai", self.stok_pita_cukai)
        delta = flt(self.qty_keping) * direction
        if self.jenis_transaksi in TRANSAKSI_MASUK:
            new_saldo = flt(stok.saldo_keping) + delta
        else:
            new_saldo = flt(stok.saldo_keping) - delta

        if new_saldo < 0:
            frappe.throw(_("Operasi dibatalkan karena menyebabkan saldo pita cukai negatif."))

        stok.saldo_keping = round(new_saldo, 4)
        stok.recalculate_derived()
        stok.save(ignore_permissions=True)
