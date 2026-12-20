"""
Helper ekspor CSV siap pakai untuk pelaporan Bea Cukai (format tabular ExSIS / CEISA DJBC).
Tidak bergantung pada frappe sehingga dapat di-unit-test langsung.
"""

from __future__ import annotations

import csv
import io
from typing import Dict, Iterable, List


def generate_ck4c_csv(header: Dict[str, object], items: Iterable[Dict[str, object]]) -> str:
    """Bangun string CSV terstruktur untuk rekap Laporan Produksi CK-4C."""
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(
        [
            "NPPBKC",
            "KPPBC",
            "NO_CK4C",
            "BULAN",
            "TAHUN",
            "MEREK_SIGARET",
            "JENIS",
            "GOLONGAN",
            "TOTAL_BATANG",
            "TOTAL_BUNGKUS",
            "TARIF_PER_BATANG",
            "NILAI_CUKAI",
        ]
    )
    for row in items:
        writer.writerow(
            [
                header.get("nppbkc", ""),
                header.get("kppbc", ""),
                header.get("no_ck4c", ""),
                header.get("bulan", ""),
                header.get("tahun", ""),
                row.get("merek_sigaret", ""),
                row.get("jenis_sigaret", ""),
                row.get("golongan", ""),
                row.get("total_batang", 0),
                row.get("total_bungkus", 0),
                row.get("tarif_per_batang", 0),
                row.get("nilai_cukai", 0),
            ]
        )
    return buf.getvalue()


def generate_mutasi_pita_csv(rows: List[Dict[str, object]]) -> str:
    """Bangun string CSV untuk Mutasi Pita Cukai."""
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(
        [
            "TANGGAL",
            "NO_MUTASI",
            "JENIS_TRANSAKSI",
            "SERI_PITA",
            "MEREK",
            "REFERENSI",
            "QTY_LEMBAR",
            "QTY_KEPING",
            "QTY_BATANG",
            "NILAI_CUKAI",
        ]
    )
    for r in rows:
        writer.writerow(
            [
                r.get("tanggal", ""),
                r.get("name", ""),
                r.get("jenis_transaksi", ""),
                r.get("stok_pita_cukai", ""),
                r.get("merek_sigaret", ""),
                r.get("referensi_dokumen", ""),
                r.get("qty_lembar", 0),
                r.get("qty_keping", 0),
                r.get("qty_batang", 0),
                r.get("nilai_cukai", 0),
            ]
        )
    return buf.getvalue()
