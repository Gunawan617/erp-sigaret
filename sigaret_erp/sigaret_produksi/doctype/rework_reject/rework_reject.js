frappe.ui.form.on("Rework Reject", {
    berat_reject_masuk_kg(frm) { hitung_rework(frm); },
    berat_cut_filler_kg(frm) { hitung_rework(frm); }
});

function hitung_rework(frm) {
    const masuk = flt(frm.doc.berat_reject_masuk_kg);
    const hasil = flt(frm.doc.berat_cut_filler_kg);
    frm.set_value("waste_kg", flt(Math.max(masuk - hasil, 0), 4));
    frm.set_value("yield_persen", masuk > 0 ? flt((hasil / masuk) * 100, 2) : 0);
}
