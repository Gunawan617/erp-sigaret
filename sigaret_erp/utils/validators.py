"""Validation helpers untuk Sigaret ERP."""

from __future__ import annotations

import re


NPPBKC_REGEX = re.compile(r"^[0-9]{4,6}\.[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,3}$|^[0-9A-Za-z.\-/]{6,25}$")


def is_valid_nppbkc(value: str) -> bool:
    """Validasi dasar format NPPBKC (Nomor Pokok Pengusaha Barang Kena Cukai)."""
    if not value:
        return False
    return bool(NPPBKC_REGEX.match(value.strip()))


def validate_non_negative(value: float, label: str = "Nilai") -> None:
    if float(value or 0) < 0:
        raise ValueError(f"{label} tidak boleh bernilai negatif.")


def validate_period_range(dari_tanggal: str, sampai_tanggal: str) -> None:
    if dari_tanggal and sampai_tanggal and str(dari_tanggal) > str(sampai_tanggal):
        raise ValueError("Tanggal mulai tidak boleh lebih besar dari tanggal akhir.")
