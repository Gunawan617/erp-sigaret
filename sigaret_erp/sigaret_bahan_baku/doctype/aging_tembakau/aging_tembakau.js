frappe.ui.form.on("Aging Tembakau", {
    tanggal_masuk(frm) { hitung_aging(frm); },
    tanggal_cek(frm) { hitung_aging(frm); },
    berat_awal_kg(frm) { hitung_aging(frm); },
    berat_akhir_kg(frm) { hitung_aging(frm); }
});

function hitung_aging(frm) {
    const awal = flt(frm.doc.berat_awal_kg);
    const akhir = flt(frm.doc.berat_akhir_kg);
    const susut_kg = Math.max(awal - akhir, 0);
    const susut_pct = awal > 0 ? (susut_kg / awal) * 100 : 0;
    frm.set_value("susut_kg", flt(susut_kg, 4));
    frm.set_value("susut_persen", flt(susut_pct, 2));
    if (frm.doc.tanggal_masuk && frm.doc.tanggal_cek) {
        const hari = frappe.datetime.get_diff(frm.doc.tanggal_cek, frm.doc.tanggal_masuk);
        frm.set_value("umur_hari", Math.max(hari, 0));
        frm.set_value("susut_per_bulan_persen", hari > 0 ? flt(susut_pct / (hari / 30), 2) : 0);
    }
}
