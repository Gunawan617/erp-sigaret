"""
Pure Python calculation helpers untuk Sigaret ERP v2.0.
Tidak bergantung pada `frappe` agar mudah di-unit-test secara standalone.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict, List


@dataclass(frozen=True)
class KonversiSigaret:
    batang: float
    bungkus: float
    slop: float
    bal: float


def convert_batang_to_units(
    batang: float,
    isi_per_bungkus: int = 12,
    bungkus_per_slop: int = 10,
    slop_per_bal: int = 20,
) -> KonversiSigaret:
    """Konversi jumlah batang sigaret ke bungkus, slop, dan bal."""
    if isi_per_bungkus <= 0 or bungkus_per_slop <= 0 or slop_per_bal <= 0:
        raise ValueError("Konversi satuan harus lebih besar dari 0.")
    batang = float(batang or 0)
    bungkus = round(batang / isi_per_bungkus, 4)
    slop = round(bungkus / bungkus_per_slop, 4)
    bal = round(slop / slop_per_bal, 4)
    return KonversiSigaret(batang=batang, bungkus=bungkus, slop=slop, bal=bal)


def convert_units_to_batang(
    bungkus: float = 0,
    slop: float = 0,
    bal: float = 0,
    isi_per_bungkus: int = 12,
    bungkus_per_slop: int = 10,
    slop_per_bal: int = 20,
) -> float:
    """Konversi bungkus/slop/bal ke total batang."""
    if isi_per_bungkus <= 0 or bungkus_per_slop <= 0 or slop_per_bal <= 0:
        raise ValueError("Konversi satuan harus lebih besar dari 0.")
    total_bungkus = (
        float(bungkus or 0)
        + float(slop or 0) * bungkus_per_slop
        + float(bal or 0) * slop_per_bal * bungkus_per_slop
    )
    return round(total_bungkus * isi_per_bungkus, 2)


def calculate_netto_berat(bruto_kg: float, tara_kg: float) -> float:
    """Hitung berat netto bahan baku (kg)."""
    bruto = float(bruto_kg or 0)
    tara = float(tara_kg or 0)
    if bruto < 0 or tara < 0:
        raise ValueError("Berat bruto dan tara tidak boleh negatif.")
    if tara > bruto:
        raise ValueError("Berat tara tidak boleh lebih besar dari berat bruto.")
    return round(bruto - tara, 4)


def calculate_susut_blending(berat_masuk_kg: float, berat_keluar_kg: float) -> Dict[str, float]:
    """Hitung susut (loss) dan yield (%) proses blending tembakau."""
    masuk = float(berat_masuk_kg or 0)
    keluar = float(berat_keluar_kg or 0)
    if masuk < 0 or keluar < 0:
        raise ValueError("Berat masuk dan keluar tidak boleh negatif.")
    if keluar > masuk:
        raise ValueError("Berat hasil blending tidak boleh melebihi total bahan masuk.")
    susut_kg = round(masuk - keluar, 4)
    susut_persen = round((susut_kg / masuk) * 100, 2) if masuk > 0 else 0.0
    yield_persen = round((keluar / masuk) * 100, 2) if masuk > 0 else 0.0
    return {
        "susut_kg": susut_kg,
        "susut_persen": susut_persen,
        "yield_persen": yield_persen,
    }


def calculate_aging_loss(berat_awal_kg: float, berat_akhir_kg: float, umur_hari: int = 0) -> Dict[str, float]:
    """Hitung susut simpan (curing/aging) tembakau dan rata-rata susut per bulan."""
    awal = float(berat_awal_kg or 0)
    akhir = float(berat_akhir_kg or 0)
    if awal < 0 or akhir < 0:
        raise ValueError("Berat awal dan akhir tidak boleh negatif.")
    if akhir > awal:
        raise ValueError("Berat setelah aging tidak boleh melebihi berat awal.")
    susut_kg = round(awal - akhir, 4)
    susut_persen = round((susut_kg / awal) * 100, 2) if awal > 0 else 0.0
    susut_per_bulan = round((susut_persen / (umur_hari / 30.0)), 2) if umur_hari > 0 else 0.0
    return {
        "susut_kg": susut_kg,
        "susut_persen": susut_persen,
        "susut_per_bulan_persen": susut_per_bulan,
    }


def calculate_rework_yield(berat_reject_masuk_kg: float, berat_cut_filler_kg: float) -> Dict[str, float]:
    """Hitung yield perolehan kembali tembakau (cut filler) dari pembongkaran rokok reject."""
    masuk = float(berat_reject_masuk_kg or 0)
    hasil = float(berat_cut_filler_kg or 0)
    if masuk < 0 or hasil < 0:
        raise ValueError("Berat reject dan hasil rework tidak boleh negatif.")
    if hasil > masuk:
        raise ValueError("Berat cut filler hasil rework tidak boleh melebihi berat reject masuk.")
    waste_kg = round(masuk - hasil, 4)
    yield_persen = round((hasil / masuk) * 100, 2) if masuk > 0 else 0.0
    return {
        "waste_kg": waste_kg,
        "yield_persen": yield_persen,
    }


def calculate_nilai_cukai(
    qty_batang: float,
    tarif_per_batang: float,
    ppn_ht_persen: float = 9.9,
    hje_per_bungkus: float = 0,
    isi_per_bungkus: int = 12,
) -> Dict[str, float]:
    """Hitung nilai cukai & estimasi PPN Hasil Tembakau (PPN HT)."""
    batang = float(qty_batang or 0)
    tarif = float(tarif_per_batang or 0)
    ppn_pct = float(ppn_ht_persen or 0)
    hje = float(hje_per_bungkus or 0)

    if batang < 0 or tarif < 0 or ppn_pct < 0 or hje < 0:
        raise ValueError("Qty, tarif cukai, PPN HT, dan HJE tidak boleh negatif.")

    nilai_cukai = round(batang * tarif, 2)
    jumlah_bungkus = (batang / isi_per_bungkus) if isi_per_bungkus > 0 else 0
    total_hje = round(jumlah_bungkus * hje, 2)
    nilai_ppn_ht = round(total_hje * (ppn_pct / 100), 2)
    total_kewajiban = round(nilai_cukai + nilai_ppn_ht, 2)

    return {
        "jumlah_bungkus": round(jumlah_bungkus, 4),
        "nilai_cukai": nilai_cukai,
        "total_hje": total_hje,
        "nilai_ppn_ht": nilai_ppn_ht,
        "total_kewajiban": total_kewajiban,
    }


def calculate_pita_cukai_from_keping(
    qty_keping: float,
    keping_per_lembar: int = 120,
    isi_per_bungkus: int = 12,
) -> Dict[str, float]:
    """Konversi jumlah keping pita cukai ke lembar pita dan total batang."""
    if keping_per_lembar <= 0 or isi_per_bungkus <= 0:
        raise ValueError("Keping per lembar dan isi per bungkus harus > 0.")
    keping = float(qty_keping or 0)
    lembar = round(keping / keping_per_lembar, 4)
    batang = round(keping * isi_per_bungkus, 2)
    return {
        "qty_lembar": lembar,
        "qty_keping": keping,
        "qty_batang": batang,
    }


def calculate_kuota_golongan_status(
    realisasi_batang: float,
    batas_max_batang: float,
    ambang_peringatan_persen: float = 80.0,
) -> Dict[str, object]:
    """Evaluasi pemakaian kuota produksi tahunan terhadap batas golongan."""
    realisasi = float(realisasi_batang or 0)
    batas = float(batas_max_batang or 0)
    if realisasi < 0 or batas < 0:
        raise ValueError("Realisasi dan batas kuota tidak boleh negatif.")
    if batas == 0:
        return {
            "sisa_kuota_batang": 0.0,
            "persen_terpakai": 0.0,
            "status": "Tidak Dibatasi",
        }
    sisa = round(batas - realisasi, 2)
    pct = round((realisasi / batas) * 100, 2)
    if realisasi > batas:
        status = "Melebihi Batas Golongan"
    elif pct >= ambang_peringatan_persen:
        status = "Peringatan Mendekati Batas"
    else:
        status = "Aman"
    return {
        "sisa_kuota_batang": sisa,
        "persen_terpakai": pct,
        "status": status,
    }


def calculate_upah_borongan(
    hasil_qty: float,
    reject_qty: float,
    tarif_per_satuan: float,
    satuan_hitung: str = "Batang",
    potongan_reject_per_satuan: float = 0.0,
) -> Dict[str, float]:
    """Hitung upah borongan SKT/packing."""
    hasil = float(hasil_qty or 0)
    reject = float(reject_qty or 0)
    tarif = float(tarif_per_satuan or 0)
    pot_reject_rate = float(potongan_reject_per_satuan or 0)

    if hasil < 0 or reject < 0 or tarif < 0 or pot_reject_rate < 0:
        raise ValueError("Qty, tarif, dan potongan reject tidak boleh negatif.")

    qty_dibayar = max(hasil - reject, 0.0)
    divisor = 1000.0 if satuan_hitung == "Ribu Batang" else 1.0

    upah_kotor = round((qty_dibayar / divisor) * tarif, 2)
    potongan_reject = round((reject / divisor) * pot_reject_rate, 2)
    upah_bersih = round(max(upah_kotor - potongan_reject, 0.0), 2)

    return {
        "qty_dibayar": round(qty_dibayar, 4),
        "upah_kotor": upah_kotor,
        "potongan_reject": potongan_reject,
        "upah_bersih": upah_bersih,
    }


def calculate_regu_borongan_split(total_upah: float, bobot_list: List[float]) -> List[float]:
    """
    Membagi total upah regu borongan SKT ke setiap anggota sesuai bobot/persentase.
    Selisih pembulatan (jika ada) ditambahkan ke anggota dengan bobot terbesar agar total eksak.
    """
    total = round(float(total_upah or 0), 2)
    if total < 0:
        raise ValueError("Total upah tidak boleh negatif.")
    if not bobot_list:
        return []
    weights = [float(w or 0) for w in bobot_list]
    if any(w < 0 for w in weights):
        raise ValueError("Bobot pembagian tidak boleh negatif.")
    total_w = sum(weights)
    if total_w <= 0:
        raise ValueError("Total bobot pembagian harus lebih besar dari 0.")

    shares = [round(total * (w / total_w), 2) for w in weights]
    diff = round(total - sum(shares), 2)
    if diff != 0:
        max_idx = weights.index(max(weights))
        shares[max_idx] = round(shares[max_idx] + diff, 2)
    return shares


def calculate_pph21_ter_estimasi(penghasilan_bruto_bulanan: float, kategori_ter: str = "A") -> Dict[str, float]:
    """
    Estimasi cepat PPh 21 TER bulanan (PMK 168/2023 bracket ringkas untuk perencanaan payroll).
    Untuk pelaporan pajak final tetap verifikasi tarif terbaru DJP.
    """
    bruto = float(penghasilan_bruto_bulanan or 0)
    if bruto <= 0:
        return {"tarif_persen": 0.0, "pph21_estimasi": 0.0}

    cat = (kategori_ter or "A").upper()
    if cat == "A":
        brackets = [(5400000, 0.0), (5650000, 0.25), (6300000, 0.75), (7500000, 1.25), (8550000, 1.5), (10050000, 2.0), (15150000, 6.0)]
    elif cat == "B":
        brackets = [(6200000, 0.0), (6500000, 0.25), (6850000, 0.5), (7300000, 0.75), (9200000, 1.5), (11250000, 2.5), (16400000, 6.0)]
    else:
        brackets = [(6600000, 0.0), (6950000, 0.25), (7350000, 0.5), (7800000, 0.75), (9800000, 1.5), (12500000, 2.5), (17950000, 6.0)]

    tarif = 9.0
    for limit, pct in brackets:
        if bruto <= limit:
            tarif = pct
            break

    pajak = round(bruto * (tarif / 100.0), 2)
    return {"tarif_persen": tarif, "pph21_estimasi": pajak}


def calculate_hpp_per_batang(
    biaya_bahan_baku: float,
    biaya_kemasan: float,
    biaya_cukai: float,
    biaya_tenaga_kerja: float,
    biaya_overhead: float,
    total_batang: float,
    isi_per_bungkus: int = 12,
) -> Dict[str, float]:
    """Hitung total HPP produksi, HPP per batang, dan HPP per bungkus."""
    batang = float(total_batang or 0)
    total_biaya = round(
        float(biaya_bahan_baku or 0)
        + float(biaya_kemasan or 0)
        + float(biaya_cukai or 0)
        + float(biaya_tenaga_kerja or 0)
        + float(biaya_overhead or 0),
        2,
    )
    hpp_batang = round(total_biaya / batang, 4) if batang > 0 else 0.0
    hpp_bungkus = round(hpp_batang * int(isi_per_bungkus or 12), 2)
    return {
        "total_biaya": total_biaya,
        "hpp_per_batang": hpp_batang,
        "hpp_per_bungkus": hpp_bungkus,
    }


def calculate_efisiensi_produksi(target_batang: float, hasil_baik_batang: float, reject_batang: float) -> Dict[str, float]:
    """Hitung persentase pencapaian target dan persentase reject produksi."""
    target = float(target_batang or 0)
    baik = float(hasil_baik_batang or 0)
    reject = float(reject_batang or 0)
    total_output = baik + reject

    pencapaian_persen = round((baik / target) * 100, 2) if target > 0 else 0.0
    reject_persen = round((reject / total_output) * 100, 2) if total_output > 0 else 0.0

    return {
        "total_output_batang": round(total_output, 2),
        "pencapaian_persen": pencapaian_persen,
        "reject_persen": reject_persen,
    }


def calculate_downtime_oee(
    waktu_rencana_menit: float,
    downtime_menit: float,
    output_aktual_batang: float = 0,
    kapasitas_ideal_per_menit: float = 0,
    output_reject_batang: float = 0,
) -> Dict[str, float]:
    """Hitung Availability, Performance, Quality, dan OEE (%) mesin SKM."""
    rencana = float(waktu_rencana_menit or 0)
    down = float(downtime_menit or 0)
    if rencana < 0 or down < 0:
        raise ValueError("Waktu rencana dan downtime tidak boleh negatif.")
    if down > rencana:
        raise ValueError("Downtime tidak boleh melebihi waktu kerja rencana.")

    run_time = rencana - down
    availability = round((run_time / rencana) * 100, 2) if rencana > 0 else 0.0

    aktual = float(output_aktual_batang or 0)
    reject = float(output_reject_batang or 0)
    ideal_rate = float(kapasitas_ideal_per_menit or 0)

    if run_time > 0 and ideal_rate > 0:
        performance = round(min((aktual / (run_time * ideal_rate)) * 100, 100.0), 2)
    else:
        performance = 100.0 if run_time > 0 else 0.0

    quality = round(((aktual - reject) / aktual) * 100, 2) if aktual > 0 else 100.0
    oee = round((availability / 100.0) * (performance / 100.0) * (quality / 100.0) * 100, 2)

    return {
        "run_time_menit": round(run_time, 2),
        "availability_persen": availability,
        "performance_persen": performance,
        "quality_persen": quality,
        "oee_persen": oee,
    }


def calculate_penundaan_jatuh_tempo(tanggal_jatuh_tempo: str, tanggal_acuan: str | None = None) -> Dict[str, object]:
    """Hitung sisa hari jatuh tempo penundaan cukai (kredit) dan statusnya."""
    due = datetime.strptime(str(tanggal_jatuh_tempo), "%Y-%m-%d").date()
    ref = datetime.strptime(str(tanggal_acuan), "%Y-%m-%d").date() if tanggal_acuan else date.today()
    sisa_hari = (due - ref).days
    if sisa_hari < 0:
        status = "Terlambat / Jatuh Tempo"
    elif sisa_hari <= 7:
        status = "Segera Jatuh Tempo"
    else:
        status = "Aktif"
    return {
        "sisa_hari": sisa_hari,
        "status_jatuh_tempo": status,
    }


def calculate_fee_mandor(total_qty: float, tarif_fee_per_satuan: float, satuan_hitung: str = "Ribu Batang") -> float:
    """Hitung insentif / fee mandor dari total hasil kerja anak buahnya."""
    qty = float(total_qty or 0)
    tarif = float(tarif_fee_per_satuan or 0)
    if qty < 0 or tarif < 0:
        raise ValueError("Qty dan tarif fee mandor tidak boleh negatif.")
    divisor = 1000.0 if satuan_hitung == "Ribu Batang" else 1.0
    return round((qty / divisor) * tarif, 2)


def calculate_rekonsiliasi_mandor(
    berat_turun_kg: float,
    berat_sisa_kg: float,
    standar_gram_per_batang: float,
    hasil_batang_aktual: float,
    toleransi_persen: float = 2.0,
) -> Dict[str, object]:
    """
    Rekonsiliasi pemakaian tembakau oleh mandor SKT ('Tembakau Turun') vs hasil batang aktual.
    """
    turun = float(berat_turun_kg or 0)
    sisa = float(berat_sisa_kg or 0)
    std_g = float(standar_gram_per_batang or 0)
    aktual = float(hasil_batang_aktual or 0)

    if turun < 0 or sisa < 0 or std_g <= 0 or aktual < 0:
        raise ValueError("Berat turun/sisa/aktual tidak boleh negatif dan standar gram/batang harus > 0.")
    if sisa > turun:
        raise ValueError("Berat tembakau sisa tidak boleh melebihi berat tembakau turun.")

    terpakai_kg = round(turun - sisa, 4)
    terpakai_gram = terpakai_kg * 1000.0
    estimasi_batang = round(terpakai_gram / std_g, 2)
    selisih_batang = round(aktual - estimasi_batang, 2)
    selisih_persen = round((selisih_batang / estimasi_batang) * 100, 2) if estimasi_batang > 0 else 0.0

    if abs(selisih_persen) <= float(toleransi_persen or 0):
        status = "Sesuai"
    elif selisih_batang < 0:
        status = "Selisih Kurang"
    else:
        status = "Selisih Lebih"

    return {
        "tembakau_terpakai_kg": terpakai_kg,
        "estimasi_hasil_batang": estimasi_batang,
        "selisih_batang": selisih_batang,
        "selisih_persen": selisih_persen,
        "status_rekonsiliasi": status,
    }


def validate_pita_merek_compatibility(
    pita_jenis: str,
    pita_golongan: str,
    pita_isi_kemasan: int,
    merek_jenis: str,
    merek_golongan: str,
    merek_isi_per_bungkus: int,
) -> List[str]:
    """
    Validasi kecocokan pita cukai dengan merek sigaret agar tidak salah tempel
    (misal pita SKT 12 dipakai ke merek SKT 16 atau beda golongan).
    Mengembalikan daftar pesan error (kosong jika cocok).
    """
    errors: List[str] = []
    if (pita_jenis or "").strip().upper() != (merek_jenis or "").strip().upper():
        errors.append(f"Jenis sigaret tidak cocok (Pita: {pita_jenis}, Merek: {merek_jenis}).")
    if (pita_golongan or "").strip().upper() != (merek_golongan or "").strip().upper():
        errors.append(f"Golongan cukai tidak cocok (Pita: {pita_golongan}, Merek: {merek_golongan}).")
    if int(pita_isi_kemasan or 0) != int(merek_isi_per_bungkus or 0):
        errors.append(
            f"Isi kemasan tidak cocok (Pita: {pita_isi_kemasan} btg, Merek: {merek_isi_per_bungkus} btg)."
        )
    return errors
