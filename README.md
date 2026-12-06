# `nbrain-sqlite-d1-mena` — Embedded SQLite3, Node `node:sqlite`, Cloudflare D1 & Turso LibSQL MENA Compliance Pack

Engineered by **[Eng. Nadeem Mohamed Badr El-Din](https://nadeembadr.com)** ([ORCID `0009-0005-5836-2631`](https://orcid.org/0009-0005-5836-2631)) — Founder of **[NBrain (`nbra.in`)](https://nbra.in)**.

Brings deterministic, zero-dependency MENA regulatory compliance directly into **Python `sqlite3`**, **Node.js 22/24 built-in `node:sqlite`**, **Cloudflare D1**, and **Turso LibSQL** edge databases:

- **Deterministic Scalar UDFs**: `mena_vat_minor`, `mena_zatca_qr`, `mena_iban_valid`, `mena_gtin14_valid`, `mena_iso6346_valid`, `mena_saudi_eosb_minor`, `mena_zakat_lunar_minor`.
- **Pure-SQL `STRICT` Tables & `RAISE(ABORT, ...)` Triggers (`sql/d1_turso_mena_pack.sql`)**: Enforces 15-digit Saudi ZATCA VAT numbers (`3...3`) and exact integer minor-unit `HALF_UP` VAT rounding inside serverless Cloudflare D1 & Turso edge databases where native C extensions cannot be loaded.

License: MIT
