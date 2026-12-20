frappe.ui.form.on("Log Kerja Regu Borongan", {
    hasil_qty_regu(frm) { hitung_total_regu(frm); },
    reject_qty_regu(frm) { hitung_total_regu(frm); },
    tarif_per_satuan(frm) { hitung_total_regu(frm); },
    satuan_hitung(frm) { hitung_total_regu(frm); }
});

function hitung_total_regu(frm) {
    const divisor = frm.doc.satuan_hitung === "Ribu Batang" ? 1000 : 1;
    const dibayar = Math.max(flt(frm.doc.hasil_qty_regu) - flt(frm.doc.reject_qty_regu), 0);
    frm.set_value("total_upah_regu", flt((dibayar / divisor) * flt(frm.doc.tarif_per_satuan), 2));
}
