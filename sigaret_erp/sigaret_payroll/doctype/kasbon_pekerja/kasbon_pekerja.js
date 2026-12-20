frappe.ui.form.on("Kasbon Pekerja", {
    jumlah_kasbon(frm) { hitung_sisa_kasbon(frm); },
    jumlah_terbayar(frm) { hitung_sisa_kasbon(frm); }
});

function hitung_sisa_kasbon(frm) {
    const sisa = Math.max(flt(frm.doc.jumlah_kasbon) - flt(frm.doc.jumlah_terbayar), 0);
    frm.set_value("sisa_kasbon", flt(sisa, 2));
    frm.set_value("status_lunas", sisa <= 0 ? "Lunas" : (flt(frm.doc.jumlah_terbayar) > 0 ? "Sebagian" : "Belum Lunas"));
}
