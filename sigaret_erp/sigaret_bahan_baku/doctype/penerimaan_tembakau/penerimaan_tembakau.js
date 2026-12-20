frappe.ui.form.on("Penerimaan Tembakau Item", {
    bruto_kg(frm, cdt, cdn) { hitung_baris_tembakau(frm, cdt, cdn); },
    tara_kg(frm, cdt, cdn) { hitung_baris_tembakau(frm, cdt, cdn); },
    harga_per_kg(frm, cdt, cdn) { hitung_baris_tembakau(frm, cdt, cdn); },
    items_remove(frm) { hitung_total_tembakau(frm); }
});

function hitung_baris_tembakau(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    const netto = Math.max(flt(row.bruto_kg) - flt(row.tara_kg), 0);
    frappe.model.set_value(cdt, cdn, "netto_kg", flt(netto, 4));
    frappe.model.set_value(cdt, cdn, "subtotal", flt(netto * flt(row.harga_per_kg), 2));
    hitung_total_tembakau(frm);
}

function hitung_total_tembakau(frm) {
    let total_netto = 0;
    let total_nilai = 0;
    (frm.doc.items || []).forEach(r => {
        total_netto += flt(r.netto_kg);
        total_nilai += flt(r.subtotal);
    });
    frm.set_value("total_netto_kg", flt(total_netto, 4));
    frm.set_value("total_nilai", flt(total_nilai, 2));
}
