import tempfile
import unittest
from pathlib import Path
import database

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.old_path = database.DB_PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        database.DB_PATH = Path(self.temp_dir.name) / "test.db"
        database.init_db()
    def tearDown(self):
        database.DB_PATH = self.old_path
        self.temp_dir.cleanup()
    def test_add_and_filter_complaint(self):
        item_id = database.add_complaint("Rice was cold", "Food quality")
        rows = database.list_complaints(category="Food quality")
        self.assertEqual(rows[0]["id"], item_id)
        self.assertEqual(rows[0]["status"], "Open")
    def test_status_update(self):
        item_id = database.add_complaint("Tap is leaking", "Water")
        database.update_status(item_id, "Resolved")
        self.assertEqual(database.list_complaints()[0]["status"], "Resolved")
    def test_empty_text_rejected(self):
        with self.assertRaises(ValueError):
            database.add_complaint("  ", "Other")

if __name__ == "__main__": unittest.main()
