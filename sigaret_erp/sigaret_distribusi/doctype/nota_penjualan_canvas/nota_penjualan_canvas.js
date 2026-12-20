frappe.ui.form.on("Nota Penjualan Canvas Item", {
    qty_slop(frm, cdt, cdn) { hitung_baris_canvas(frm, cdt, cdn); },
    harga_per_slop(frm, cdt, cdn) { hitung_baris_canvas(frm, cdt, cdn); },
    diskon_rp(frm, cdt, cdn) { hitung_baris_canvas(frm, cdt, cdn); },
    items_remove(frm) { hitung_total_canvas(frm); }
});

frappe.ui.form.on("Nota Penjualan Canvas", {
    jumlah_dibayar(frm) { hitung_total_canvas(frm); }
});

function hitung_baris_canvas(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    const sub = Math.max(flt(row.qty_slop) * flt(row.harga_per_slop) - flt(row.diskon_rp), 0);
    frappe.model.set_value(cdt, cdn, "subtotal", flt(sub, 2));
    hitung_total_canvas(frm);
}

function hitung_total_canvas(frm) {
    let total = 0;
    (frm.doc.items || []).forEach(r => { total += flt(r.subtotal); });
    const sisa = Math.max(total - flt(frm.doc.jumlah_dibayar), 0);
    frm.set_value("total_tagihan", flt(total, 2));
    frm.set_value("sisa_piutang", flt(sisa, 2));
    frm.set_value("status_bayar", sisa <= 0 ? "Lunas" : (flt(frm.doc.jumlah_dibayar) > 0 ? "Sebagian" : "Belum Lunas"));
}
