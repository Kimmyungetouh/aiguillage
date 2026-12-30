import tempfile
import unittest

from shop.errors import NotFoundError
from shop.storage import Store


class StorageTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.items = Store(folder.name).collection("items", "item", "I")

    def test_adds_saves_and_reads(self):
        first = self.items.add({"name": "a"})
        self.items.add({"name": "b"})
        self.items.save(dict(first, name="c"))
        self.assertEqual([r["name"] for r in self.items.all()], ["c", "b"])
        self.assertEqual(self.items.get("I-0002")["name"], "b")

    def test_missing_record(self):
        self.assertIsNone(self.items.find("I-0009"))
        with self.assertRaises(NotFoundError):
            self.items.get("I-0009")
