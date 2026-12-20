frappe.ui.form.on("Tembakau Turun Mandor", {
    berat_tembakau_turun_kg(frm) { hitung_rekonsiliasi_ttm(frm); },
    berat_tembakau_sisa_kg(frm) { hitung_rekonsiliasi_ttm(frm); },
    standar_gram_per_batang(frm) { hitung_rekonsiliasi_ttm(frm); },
    hasil_batang_aktual(frm) { hitung_rekonsiliasi_ttm(frm); },
    toleransi_persen(frm) { hitung_rekonsiliasi_ttm(frm); }
});

function hitung_rekonsiliasi_ttm(frm) {
    const turun = flt(frm.doc.berat_tembakau_turun_kg);
    const sisa = flt(frm.doc.berat_tembakau_sisa_kg);
    const std_g = flt(frm.doc.standar_gram_per_batang);
    const aktual = flt(frm.doc.hasil_batang_aktual);
    const tol = flt(frm.doc.toleransi_persen || 2);

    const terpakai = Math.max(turun - sisa, 0);
    const estimasi = std_g > 0 ? (terpakai * 1000) / std_g : 0;
    const selisih = aktual - estimasi;
    const persen = estimasi > 0 ? (selisih / estimasi) * 100 : 0;
    const status = Math.abs(persen) <= tol ? "Sesuai" : (selisih < 0 ? "Selisih Kurang" : "Selisih Lebih");

    frm.set_value("tembakau_terpakai_kg", flt(terpakai, 4));
    frm.set_value("estimasi_hasil_batang", flt(estimasi, 2));
    frm.set_value("selisih_batang", flt(selisih, 2));
    frm.set_value("selisih_persen", flt(persen, 2));
    frm.set_value("status_rekonsiliasi", status);
}
