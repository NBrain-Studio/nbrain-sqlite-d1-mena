const assert = require("assert");
const fs = require("fs");
const path = require("path");
const { DatabaseSync } = require("node:sqlite");
const { registerNBrainNodeSqlite } = require("./nbrain-sqlite-mena.js");

const db = registerNBrainNodeSqlite(new DatabaseSync(":memory:"));
db.exec(fs.readFileSync(path.join(__dirname, "..", "sql", "d1_turso_mena_pack.sql"), "utf8"));
const row = db.prepare(
  "SELECT mena_vat_minor(10005, 'SA') AS vat, mena_gtin14_valid('06281000001233') AS gtin, " +
  "mena_saudi_eosb_minor(1200000, 1095, 'RESIGNATION') AS eosb, mena_zakat_lunar_minor(40000000, 2850000) AS zakat"
).get();
assert.strictEqual(row.vat, 1501);
assert.strictEqual(row.gtin, 1);
assert.strictEqual(row.eosb, 600000);
assert.strictEqual(row.zakat, 1000000);

db.prepare("INSERT INTO mena_invoices_minor VALUES ('INV-1', 'SA', '300123456789003', 10005, 1501, 11506)").run();
assert.throws(() => {
  db.prepare("INSERT INTO mena_invoices_minor VALUES ('INV-2', 'SA', '300123456789003', 10005, 1500, 11505)").run();
}, /ZATCA_VAT_HALF_UP_MISMATCH/);
console.log("NODE_SQLITE_D1_PARITY_OK");
