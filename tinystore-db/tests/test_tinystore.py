"""Unit tests for TinyStore covering the core storage guarantees."""

import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tinystore import TinyStore  # noqa: E402


class TinyStoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="tinystore-test-")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_put_get_roundtrip(self):
        store = TinyStore(self.dir)
        store.put("a", "1")
        store.put("b", "2")
        self.assertEqual(store.get("a"), "1")
        self.assertEqual(store.get("b"), "2")
        self.assertIsNone(store.get("missing"))
        self.assertIn("a", store)
        store.close()

    def test_update_overwrites(self):
        store = TinyStore(self.dir)
        store.put("k", "old")
        store.put("k", "new")
        self.assertEqual(store.get("k"), "new")
        store.close()

    def test_delete_tombstone(self):
        store = TinyStore(self.dir)
        store.put("gone", "value")
        store.delete("gone")
        self.assertIsNone(store.get("gone"))
        self.assertNotIn("gone", store)
        store.close()

    def test_persistence_across_reopen(self):
        store = TinyStore(self.dir, memtable_limit=5)
        for i in range(20):
            store.put("key%02d" % i, "val%02d" % i)
        store.close()

        reopened = TinyStore(self.dir, memtable_limit=5)
        for i in range(20):
            self.assertEqual(reopened.get("key%02d" % i), "val%02d" % i)
        reopened.close()

    def test_delete_persists_across_reopen(self):
        store = TinyStore(self.dir, memtable_limit=3)
        store.put("x", "1")
        store.put("y", "2")
        store.delete("x")
        store.close()

        reopened = TinyStore(self.dir, memtable_limit=3)
        self.assertIsNone(reopened.get("x"))
        self.assertEqual(reopened.get("y"), "2")
        reopened.close()

    def test_crash_recovery_replays_wal(self):
        # Write records but never flush the memtable or close cleanly, then
        # simulate a crash by dropping the object and reopening the directory.
        store = TinyStore(self.dir, memtable_limit=10000)
        store.put("durable", "yes")
        store.put("also", "here")
        store._wal.flush()  # data is in the WAL, memtable never flushed
        del store

        # A fresh instance must recover both writes purely from the WAL.
        recovered = TinyStore(self.dir, memtable_limit=10000)
        self.assertEqual(recovered.stats()["segments"], 0)
        self.assertEqual(recovered.get("durable"), "yes")
        self.assertEqual(recovered.get("also"), "here")
        recovered.close()

    def test_compaction_correctness(self):
        store = TinyStore(self.dir, memtable_limit=10)
        # Create several segments with overwrites and deletes.
        for i in range(50):
            store.put("key%03d" % i, "v1-%03d" % i)
        for i in range(0, 50, 2):
            store.put("key%03d" % i, "v2-%03d" % i)  # overwrite evens
        for i in range(1, 50, 10):
            store.delete("key%03d" % i)  # delete a few odds

        segments_before = store.stats()["segments"]
        self.assertGreater(segments_before, 1)

        live = store.compact()
        stats_after = store.stats()
        self.assertEqual(stats_after["segments"], 1)

        # Deleted keys must be gone; overwrites must reflect the newest value.
        for i in range(1, 50, 10):
            self.assertIsNone(store.get("key%03d" % i))
        for i in range(0, 50, 2):
            self.assertEqual(store.get("key%03d" % i), "v2-%03d" % i)

        expected_live = 50 - len(range(1, 50, 10))
        self.assertEqual(live, expected_live)
        self.assertEqual(stats_after["live_keys"], expected_live)
        store.close()

    def test_compaction_drops_tombstones_on_disk(self):
        store = TinyStore(self.dir, memtable_limit=5)
        for i in range(20):
            store.put("k%02d" % i, str(i))
        for i in range(20):
            store.delete("k%02d" % i)
        store.compact()

        # After compaction no live keys remain and exactly one empty segment.
        self.assertEqual(list(store.scan()), [])
        self.assertEqual(store.stats()["segments"], 1)
        store.close()

    def test_scan_is_sorted_and_ranged(self):
        store = TinyStore(self.dir, memtable_limit=4)
        for key in ["d", "a", "c", "b", "e"]:
            store.put(key, key.upper())
        result = list(store.scan())
        self.assertEqual([k for k, _ in result], ["a", "b", "c", "d", "e"])

        ranged = list(store.scan(start="b", end="d"))
        self.assertEqual([k for k, _ in ranged], ["b", "c"])
        store.close()

    def test_get_checks_newest_segment_first(self):
        store = TinyStore(self.dir, memtable_limit=2)
        store.put("k", "old")  # flushed to an early segment
        store.put("filler", "x")
        store.put("k", "new")  # flushed to a later segment
        store.put("filler2", "y")
        self.assertEqual(store.get("k"), "new")
        store.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
