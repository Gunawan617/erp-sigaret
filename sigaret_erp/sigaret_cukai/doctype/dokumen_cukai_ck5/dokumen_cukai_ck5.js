frappe.ui.form.on("Dokumen Cukai CK5 Item", {
    merek_sigaret(frm, cdt, cdn) { hitung_baris_ck5(frm, cdt, cdn); },
    qty_batang(frm, cdt, cdn) { hitung_baris_ck5(frm, cdt, cdn); }
});

function hitung_baris_ck5(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    if (!row.merek_sigaret || !row.qty_batang) return;
    frappe.db.get_value(
        "Master Merek Sigaret",
        row.merek_sigaret,
        ["isi_per_bungkus", "bungkus_per_slop", "slop_per_bal", "tarif_cukai_per_batang"],
        (r) => {
            if (!r) return;
            const bungkus = flt(row.qty_batang) / (flt(r.isi_per_bungkus) || 12);
            const bal = bungkus / ((flt(r.bungkus_per_slop) || 10) * (flt(r.slop_per_bal) || 20));
            const nilai = flt(row.qty_batang) * flt(r.tarif_cukai_per_batang);
            frappe.model.set_value(cdt, cdn, "qty_bungkus", flt(bungkus, 4));
            frappe.model.set_value(cdt, cdn, "qty_bal", flt(bal, 4));
            frappe.model.set_value(cdt, cdn, "nilai_cukai", flt(nilai, 2));
        }
    );
}
