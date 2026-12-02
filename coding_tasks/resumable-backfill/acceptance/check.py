from pathlib import Path
import sqlite3
import tempfile
import unittest

SQL = (Path(__file__).resolve().parents[1] / "starter/work.sql").read_text()


class Migration(unittest.TestCase):
    def test_restart_with_concurrent_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "database"
            db = sqlite3.connect(path)
            db.execute("CREATE TABLE profiles(id INTEGER PRIMARY KEY,legacy_name TEXT NOT NULL,display_name TEXT)")
            db.executemany("INSERT INTO profiles VALUES(?,?,?)", [
                (3, " Alice ", None), (10, "Bob", ""), (21, " Cam ", None),
                (80, " Dee ", None), (95, " Eli ", None)])
            db.execute(SQL, {"batch": 2})
            self.assertEqual(db.execute("SELECT display_name FROM profiles ORDER BY id").fetchall(),
                             [("Alice",), ("",), ("Cam",), (None,), (None,)])
            db.commit()
            db.close()
            db = sqlite3.connect(path)
            self.addCleanup(db.close)
            with db:
                db.execute("UPDATE profiles SET display_name='Manual' WHERE id=80")
                db.execute("UPDATE profiles SET display_name='Changed' WHERE id=3")
            for _ in range(3):
                with db:
                    db.execute(SQL, {"batch": 1})
            self.assertEqual(db.execute("SELECT id, display_name FROM profiles ORDER BY id").fetchall(),
                             [(3, "Changed"), (10, ""), (21, "Cam"), (80, "Manual"), (95, "Eli")])


if __name__ == "__main__":
    unittest.main()
