"""Validate real bundled data and transactional recovery without the GUI/CAD runtime."""
from contextlib import closing
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "src/osdag/data/ResourceFiles/Database/Intg_osdag.sql"
spec = spec_from_file_location("catalogue_bootstrap", ROOT / "src/osdag/catalogue_bootstrap.py")
catalogue = module_from_spec(spec)
spec.loader.exec_module(catalogue)


class CatalogueBootstrapTests(TestCase):
    def test_real_bundle_bootstraps_under_path_with_spaces_without_a_shell(self):
        with TemporaryDirectory(prefix="Osdag catalogue QA ") as work:
            target = Path(work) / "Steel tables.sqlite"
            source = Path(work) / "Vendor input.sql"
            source.write_bytes(SQL.read_bytes())
            touched_before = source.stat().st_mtime_ns
            self.assertEqual(catalogue.ensure_catalogue(source, target), target)
            self.assertEqual(source.stat().st_mtime_ns, touched_before)
            with closing(sqlite3.connect(target)) as db:
                self.assertEqual(db.execute("PRAGMA quick_check").fetchall(), [("ok",)])
                self.assertGreater(db.execute("SELECT COUNT(*) FROM Bolt").fetchone()[0], 0)
                self.assertGreater(db.execute("SELECT COUNT(*) FROM Material").fetchone()[0], 0)
                self.assertGreater(db.execute("SELECT COUNT(*) FROM Beams").fetchone()[0], 0)

    def test_nonempty_catalogue_is_preserved_even_if_source_is_replaced(self):
        with TemporaryDirectory() as work:
            target = Path(work) / "catalogue.sqlite"
            catalogue.ensure_catalogue(SQL, target)
            with closing(sqlite3.connect(target)) as db:
                db.execute("CREATE TABLE LocalNote (message TEXT);")
                db.execute("INSERT INTO LocalNote VALUES ('preserve custom row')")
                db.commit()
            before = target.read_bytes()
            bad_sql = Path(work) / "newer.sql"
            bad_sql.write_text("SELECT invalid syntax !;", encoding="utf-8")
            catalogue.ensure_catalogue(bad_sql, target)
            self.assertEqual(target.read_bytes(), before)

    def test_bad_seed_leaves_no_partial_catalogue_and_existing_invalid_bytes_are_untouched(self):
        with TemporaryDirectory() as work:
            target = Path(work) / "catalogue.sqlite"
            source = Path(work) / "bad.sql"
            source.write_text("CREATE TABLE Bolt (Bolt_diameter TEXT);", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Cannot initialize Osdag catalogue"):
                catalogue.ensure_catalogue(source, target)
            self.assertEqual(list(Path(work).glob("*.sqlite")), [])
            target.write_bytes(b"this nonempty catalogue is intentionally invalid")
            original = target.read_bytes()
            with self.assertRaisesRegex(RuntimeError, "back up and inspect"):
                catalogue.ensure_catalogue(SQL, target)
            self.assertEqual(target.read_bytes(), original)

    def test_zero_byte_placeholder_recovers_from_real_seed(self):
        with TemporaryDirectory() as work:
            target = Path(work) / "catalogue.sqlite"
            target.touch()
            catalogue.ensure_catalogue(SQL, target)
            self.assertGreater(target.stat().st_size, 0)
