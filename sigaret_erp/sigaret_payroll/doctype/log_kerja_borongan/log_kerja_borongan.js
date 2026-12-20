frappe.ui.form.on("Log Kerja Borongan", {
    tarif_borongan(frm) {
        if (!frm.doc.tarif_borongan) return;
        frappe.db.get_value(
            "Tarif Borongan",
            frm.doc.tarif_borongan,
            ["satuan_hitung", "tarif_per_satuan", "potongan_reject_per_satuan"],
            (r) => {
                if (!r) return;
                frm.set_value("satuan_hitung", r.satuan_hitung);
                frm.set_value("tarif_per_satuan", r.tarif_per_satuan);
                frm.set_value("potongan_reject_per_satuan", r.potongan_reject_per_satuan);
            }
        );
    }
});

frappe.ui.form.on("Log Kerja Borongan Detail", {
    hasil_qty(frm, cdt, cdn) { hitung_upah_baris(frm, cdt, cdn); },
    reject_qty(frm, cdt, cdn) { hitung_upah_baris(frm, cdt, cdn); }
});

function hitung_upah_baris(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    const divisor = frm.doc.satuan_hitung === "Ribu Batang" ? 1000 : 1;
    const qty_dibayar = Math.max(flt(row.hasil_qty) - flt(row.reject_qty), 0);
    const upah_kotor = (qty_dibayar / divisor) * flt(frm.doc.tarif_per_satuan);
    const pot_reject = (flt(row.reject_qty) / divisor) * flt(frm.doc.potongan_reject_per_satuan);
    const upah_bersih = Math.max(upah_kotor - pot_reject, 0);
    frappe.model.set_value(cdt, cdn, "qty_dibayar", flt(qty_dibayar, 4));
    frappe.model.set_value(cdt, cdn, "upah_kotor", flt(upah_kotor, 2));
    frappe.model.set_value(cdt, cdn, "potongan_reject", flt(pot_reject, 2));
    frappe.model.set_value(cdt, cdn, "upah_bersih", flt(upah_bersih, 2));
}
