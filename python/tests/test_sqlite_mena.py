import sqlite3, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nbrain_sqlite_mena import register_nbrain_sqlite

class TestSqliteMena(unittest.TestCase):
    def test_udfs_and_d1_triggers(self):
        conn = register_nbrain_sqlite(sqlite3.connect(":memory:"))
        sql_pack = (Path(__file__).resolve().parents[2] / "sql" / "d1_turso_mena_pack.sql").read_text(encoding="utf-8")
        conn.executescript(sql_pack)

        vat, gtin_ok, cont_ok, eosb, zakat = conn.execute(
            "SELECT mena_vat_minor(10005, 'SA'), mena_gtin14_valid('06281000001233'), "
            "mena_iso6346_valid('CSQU3054383'), mena_saudi_eosb_minor(1200000, 1095, 'RESIGNATION'), "
            "mena_zakat_lunar_minor(40000000, 2850000)"
        ).fetchone()
        self.assertEqual(vat, 1501)  # 100.05 * 15% = 15.0075 -> 15.01 (1501 halalas HALF_UP)
        self.assertEqual(gtin_ok, 1)
        self.assertEqual(cont_ok, 1)
        self.assertEqual(eosb, 600000)  # 3y at 12,000 SAR: Art84=18,000, Resignation 1/3 = 6,000.00 SAR (600,000 halalas)
        self.assertEqual(zakat, 1000000)

        # Valid Saudi invoice passes STRICT D1 trigger
        conn.execute("INSERT INTO mena_invoices_minor VALUES ('INV-1', 'SA', '300123456789003', 10005, 1501, 11506)")
        # Wrong VAT halala triggers ZATCA_VAT_HALF_UP_MISMATCH
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO mena_invoices_minor VALUES ('INV-2', 'SA', '300123456789003', 10005, 1500, 11505)")

if __name__ == "__main__":
    unittest.main()
