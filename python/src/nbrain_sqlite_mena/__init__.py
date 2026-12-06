"""Deterministic SQLite3 User-Defined Functions (UDFs) for MENA FinTech, Tax, Customs & Healthcare.

Registers 8 deterministic scalar SQL functions onto any Python `sqlite3.Connection` with zero external dependencies:
- mena_vat_minor(net_minor, country_code) -> integer minor-unit VAT (HALF_UP)
- mena_zatca_qr(seller, vat_no, iso_ts, total_str, vat_str) -> Base64 TLV QR
- mena_iban_valid(iban) -> 1 or 0
- mena_gtin14_valid(gtin14) -> 1 or 0
- mena_iso6346_valid(container_no) -> 1 or 0
- mena_saudi_eosb_minor(monthly_wage_minor, service_days, reason) -> integer halalas
- mena_zakat_lunar_minor(net_zakatable_minor, nisab_minor) -> integer minor-unit Zakat (2.5%)

Engineered by Eng. Nadeem Mohamed Badr El-Din (https://nadeembadr.com) at NBrain (https://nbra.in).
"""
from __future__ import annotations

import base64
import re
import sqlite3
from decimal import ROUND_HALF_UP, Decimal

__all__ = ["register_nbrain_sqlite"]

VAT_BPS = {"SA": 1500, "EG": 1400, "AE": 500, "BH": 1000, "OM": 500, "JO": 1600, "MA": 2000, "TN": 1900}
IBAN_LEN = {"SA": 24, "AE": 23, "EG": 29, "BH": 22, "KW": 30, "QA": 29, "OM": 23, "JO": 30, "MA": 28, "TN": 24}

_ISO6346_MAP = {}
_v = 10
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if _v % 11 == 0:
        _v += 1
    _ISO6346_MAP[_c] = _v
    _v += 1


def _div_half_up(num: int, den: int) -> int:
    return (num * 2 + den) // (2 * den)


def sql_mena_vat_minor(net_minor: int, country_code: str) -> int:
    bps = VAT_BPS[str(country_code).upper()]
    return _div_half_up(int(net_minor) * bps, 10000)


def sql_mena_zatca_qr(seller: str, vat_no: str, iso_ts: str, total_str: str, vat_str: str) -> str:
    vat = str(vat_no).strip()
    if not re.fullmatch(r"3\d{13}3", vat):
        raise ValueError("Invalid Saudi 15-digit VAT number")
    t_fmt = f"{Decimal(str(total_str)):.2f}"
    v_fmt = f"{Decimal(str(vat_str)):.2f}"
    buf = bytearray()
    for tag, val in enumerate([str(seller), vat, str(iso_ts), t_fmt, v_fmt], start=1):
        b = val.encode("utf-8")
        buf += bytes([tag, len(b)]) + b
    return base64.b64encode(bytes(buf)).decode("ascii")


def sql_mena_iban_valid(iban: str) -> int:
    s = re.sub(r"\s+", "", str(iban or "").upper())
    if len(s) < 15 or not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]+", s):
        return 0
    cc = s[:2]
    if cc in IBAN_LEN and len(s) != IBAN_LEN[cc]:
        return 0
    rem = 0
    for ch in s[4:] + s[:4]:
        val = str(ord(ch) - 55) if ch.isalpha() else ch
        for d in val:
            rem = (rem * 10 + int(d)) % 97
    return 1 if rem == 1 else 0


def sql_mena_gtin14_valid(gtin: str) -> int:
    s = str(gtin or "").strip()
    if len(s) != 14 or not s.isdigit():
        return 0
    tot = sum(int(ch) * (3 if i % 2 == 0 else 1) for i, ch in enumerate(reversed(s[:-1])))
    return 1 if str((10 - (tot % 10)) % 10) == s[-1] else 0


def sql_mena_iso6346_valid(code: str) -> int:
    s = re.sub(r"[\s\-]", "", str(code or "").upper())
    if len(s) != 11 or not s[:3].isalpha() or s[3] not in ("U", "J", "Z", "R") or not s[4:].isdigit():
        return 0
    tot = sum((_ISO6346_MAP[c] if c.isalpha() else int(c)) * (1 << i) for i, c in enumerate(s[:10]))
    return 1 if str((tot % 11) % 10) == s[10] else 0


def sql_mena_saudi_eosb_minor(wage_minor: int, service_days: int, reason: str = "TERMINATION") -> int:
    w = int(wage_minor)
    d = int(service_days)
    d1, d2 = min(d, 1825), max(0, d - 1825)
    base_num = w * (d1 + 2 * d2)
    if str(reason).upper() == "RESIGNATION":
        if d < 730:
            return 0
        if d < 1825:
            return _div_half_up(base_num, 2190)
        if d < 3650:
            return _div_half_up(base_num * 2, 2190)
    return _div_half_up(base_num, 730)


def sql_mena_zakat_lunar_minor(net_minor: int, nisab_minor: int) -> int:
    n = int(net_minor)
    return _div_half_up(n * 250, 10000) if n >= int(nisab_minor) else 0


def register_nbrain_sqlite(conn: sqlite3.Connection) -> sqlite3.Connection:
    """Registers deterministic MENA compliance UDFs on an open sqlite3.Connection."""
    conn.create_function("mena_vat_minor", 2, sql_mena_vat_minor, deterministic=True)
    conn.create_function("mena_zatca_qr", 5, sql_mena_zatca_qr, deterministic=True)
    conn.create_function("mena_iban_valid", 1, sql_mena_iban_valid, deterministic=True)
    conn.create_function("mena_gtin14_valid", 1, sql_mena_gtin14_valid, deterministic=True)
    conn.create_function("mena_iso6346_valid", 1, sql_mena_iso6346_valid, deterministic=True)
    conn.create_function("mena_saudi_eosb_minor", 3, sql_mena_saudi_eosb_minor, deterministic=True)
    conn.create_function("mena_zakat_lunar_minor", 2, sql_mena_zakat_lunar_minor, deterministic=True)
    return conn
