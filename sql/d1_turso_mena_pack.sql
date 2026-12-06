-- NBrain MENA Compliance Schema & Deterministic Triggers for Cloudflare D1, Turso LibSQL & SQLite 3.38+
-- Engineered by Eng. Nadeem Mohamed Badr El-Din (https://nadeembadr.com) at NBrain (https://nbra.in)
-- Uses integer minor units (halalas / piastres / fils / baisas) with exact HALF_UP integer division: (num * 2 + den) / (2 * den)

CREATE TABLE IF NOT EXISTS mena_vat_rates (
    country_code TEXT PRIMARY KEY CHECK (length(country_code) = 2),
    rate_bps     INTEGER NOT NULL CHECK (typeof(rate_bps) = 'integer' AND rate_bps >= 0),
    decimals     INTEGER NOT NULL CHECK (decimals IN (2, 3)),
    currency     TEXT NOT NULL
);

INSERT OR REPLACE INTO mena_vat_rates (country_code, rate_bps, decimals, currency) VALUES
    ('SA', 1500, 2, 'SAR'),
    ('EG', 1400, 2, 'EGP'),
    ('AE',  500, 2, 'AED'),
    ('BH', 1000, 3, 'BHD'),
    ('OM',  500, 3, 'OMR'),
    ('JO', 1600, 3, 'JOD'),
    ('MA', 2000, 2, 'MAD'),
    ('TN', 1900, 3, 'TND');

CREATE TABLE IF NOT EXISTS mena_invoices_minor (
    invoice_id       TEXT PRIMARY KEY,
    country_code     TEXT NOT NULL REFERENCES mena_vat_rates(country_code),
    seller_vat_no    TEXT NOT NULL,
    net_minor        INTEGER NOT NULL CHECK (typeof(net_minor) = 'integer' AND net_minor >= 0),
    vat_minor        INTEGER NOT NULL CHECK (typeof(vat_minor) = 'integer' AND vat_minor >= 0),
    gross_minor      INTEGER NOT NULL CHECK (typeof(gross_minor) = 'integer' AND gross_minor = net_minor + vat_minor)
);

CREATE TRIGGER IF NOT EXISTS trg_validate_saudi_zatca_invoice
BEFORE INSERT ON mena_invoices_minor
WHEN NEW.country_code = 'SA'
BEGIN
    SELECT CASE
        WHEN length(NEW.seller_vat_no) != 15
          OR substr(NEW.seller_vat_no, 1, 1) != '3'
          OR substr(NEW.seller_vat_no, 15, 1) != '3'
          OR NEW.seller_vat_no GLOB '*[^0-9]*'
        THEN RAISE(ABORT, 'ZATCA_INVALID_15_DIGIT_VAT_NO')
        WHEN NEW.vat_minor != ((NEW.net_minor * 1500 * 2 + 10000) / 20000)
        THEN RAISE(ABORT, 'ZATCA_VAT_HALF_UP_MISMATCH')
    END;
END;
