frappe.ui.form.on("Racikan Blending", {
    total_berat_keluar_kg(frm) { hitung_susut_blending(frm); }
});

frappe.ui.form.on("Racikan Blending Item", {
    berat_kg(frm) { hitung_susut_blending(frm); },
    items_remove(frm) { hitung_susut_blending(frm); }
});

function hitung_susut_blending(frm) {
    let masuk = 0;
    (frm.doc.items || []).forEach(r => { masuk += flt(r.berat_kg); });
    const keluar = flt(frm.doc.total_berat_keluar_kg);
    const susut_kg = Math.max(masuk - keluar, 0);
    const susut_pct = masuk > 0 ? (susut_kg / masuk) * 100 : 0;
    const yield_pct = masuk > 0 ? (keluar / masuk) * 100 : 0;
    frm.set_value("total_berat_masuk_kg", flt(masuk, 4));
    frm.set_value("susut_kg", flt(susut_kg, 4));
    frm.set_value("susut_persen", flt(susut_pct, 2));
    frm.set_value("yield_persen", flt(yield_pct, 2));
}
