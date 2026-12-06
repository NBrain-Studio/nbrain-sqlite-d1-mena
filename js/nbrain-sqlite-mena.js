/*! nbrain-sqlite-mena v1.0.0 | Zero-dependency Node 22.5+/24+ built-in node:sqlite UDF registrar | MIT | NBrain */
"use strict";
const VAT_BPS = { SA: 1500n, EG: 1400n, AE: 500n, BH: 1000n, OM: 500n, JO: 1600n, MA: 2000n, TN: 1900n };
const IBAN_LEN = { SA: 24, AE: 23, EG: 29, BH: 22, KW: 30, QA: 29, OM: 23, JO: 30, MA: 28, TN: 24 };

function divHalfUp(num, den) {
  return Number((BigInt(num) * 2n + BigInt(den)) / (2n * BigInt(den)));
}

function registerNBrainNodeSqlite(db) {
  db.function("mena_vat_minor", { deterministic: true }, (netMinor, cc) => {
    const bps = VAT_BPS[String(cc).toUpperCase()];
    if (bps === undefined) throw new Error("Unsupported country: " + cc);
    return divHalfUp(BigInt(netMinor) * bps, 10000n);
  });
  db.function("mena_iban_valid", { deterministic: true }, (iban) => {
    const s = String(iban || "").replace(/\s+/g, "").toUpperCase();
    if (s.length < 15 || !/^[A-Z]{2}\d{2}[A-Z0-9]+$/.test(s)) return 0;
    const cc = s.slice(0, 2);
    if (IBAN_LEN[cc] && s.length !== IBAN_LEN[cc]) return 0;
    let rem = 0;
    for (const ch of s.slice(4) + s.slice(0, 4)) {
      const v = ch >= "A" && ch <= "Z" ? String(ch.charCodeAt(0) - 55) : ch;
      for (const d of v) rem = (rem * 10 + Number(d)) % 97;
    }
    return rem === 1 ? 1 : 0;
  });
  db.function("mena_gtin14_valid", { deterministic: true }, (gtin) => {
    const s = String(gtin || "").trim();
    if (!/^\d{14}$/.test(s)) return 0;
    let tot = 0;
    for (let i = 0; i < 13; i++) tot += (s.charCodeAt(12 - i) - 48) * (i % 2 === 0 ? 3 : 1);
    return String((10 - (tot % 10)) % 10) === s[13] ? 1 : 0;
  });
  db.function("mena_saudi_eosb_minor", { deterministic: true }, (wageMinor, days, reason) => {
    const w = BigInt(wageMinor), d = BigInt(days);
    const d1 = d < 1825n ? d : 1825n;
    const d2 = d > 1825n ? d - 1825n : 0n;
    const baseNum = w * (d1 + 2n * d2);
    if (String(reason).toUpperCase() === "RESIGNATION") {
      if (d < 730n) return 0;
      if (d < 1825n) return divHalfUp(baseNum, 2190n);
      if (d < 3650n) return divHalfUp(baseNum * 2n, 2190n);
    }
    return divHalfUp(baseNum, 730n);
  });
  db.function("mena_zakat_lunar_minor", { deterministic: true }, (netMinor, nisabMinor) => {
    const n = BigInt(netMinor);
    return n >= BigInt(nisabMinor) ? divHalfUp(n * 250n, 10000n) : 0;
  });
  return db;
}

module.exports = { registerNBrainNodeSqlite };
