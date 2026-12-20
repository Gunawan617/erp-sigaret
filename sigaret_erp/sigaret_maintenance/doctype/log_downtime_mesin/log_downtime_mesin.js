frappe.ui.form.on("Log Downtime Mesin", {
    waktu_rencana_menit(frm) { hitung_oee_live(frm); },
    downtime_menit(frm) { hitung_oee_live(frm); },
    output_aktual_batang(frm) { hitung_oee_live(frm); },
    output_reject_batang(frm) { hitung_oee_live(frm); }
});

function hitung_oee_live(frm) {
    const rencana = flt(frm.doc.waktu_rencana_menit);
    const down = flt(frm.doc.downtime_menit);
    const run = Math.max(rencana - down, 0);
    const avail = rencana > 0 ? (run / rencana) * 100 : 0;
    const aktual = flt(frm.doc.output_aktual_batang);
    const reject = flt(frm.doc.output_reject_batang);
    const qual = aktual > 0 ? ((aktual - reject) / aktual) * 100 : 100;
    frm.set_value("run_time_menit", flt(run, 2));
    frm.set_value("availability_persen", flt(avail, 2));
    frm.set_value("quality_persen", flt(qual, 2));
}
