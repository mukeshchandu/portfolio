"""Core storage engine for TinyStore.

Implements an LSM-style key-value store built from stdlib only:

* an append-only Write-Ahead Log (WAL) for durability,
* an in-memory memtable (a plain dict flushed in sorted order),
* immutable on-disk sorted string table (SSTable) segment files,
* a sparse per-segment index with bisect-based lookup,
* tombstone based deletes and crash recovery by replaying the WAL,
* segment compaction that merges segments and drops dead keys.
"""

import bisect
import glob
import json
import os
import re
import threading

# Marker object used inside the memtable to represent a deleted key.
_TOMBSTONE = object()

# Sentinel written to disk for a tombstone record.
_DISK_TOMBSTONE = "\x00__tombstone__"


def _encode(key, value):
    """Serialise a single record to one line of JSON text."""
    if value is _TOMBSTONE:
        payload = {"k": key, "t": True}
    else:
        payload = {"k": key, "v": value}
    return json.dumps(payload, ensure_ascii=False) + "\n"


def _decode(line):
    """Parse a single record line into a (key, value) pair."""
    payload = json.loads(line)
    if payload.get("t"):
        return payload["k"], _TOMBSTONE
    return payload["k"], payload["v"]


class TinyStore:
    """A persistent embedded key-value store.

    Parameters
    ----------
    path:
        Directory that holds the WAL and all segment files. Created if missing.
    memtable_limit:
        Number of entries held in memory before the memtable is flushed to a
        new immutable segment on disk.
    sparse_interval:
        One out of every ``sparse_interval`` keys is stored in the in-memory
        sparse index for each segment, trading memory for lookup speed.
    """

    def __init__(self, path, memtable_limit=1000, sparse_interval=64):
        self.path = path
        self.memtable_limit = memtable_limit
        self.sparse_interval = sparse_interval
        self._lock = threading.RLock()

        os.makedirs(self.path, exist_ok=True)
        self._wal_path = os.path.join(self.path, "wal.log")

        # memtable maps key -> value (or _TOMBSTONE).
        self._memtable = {}
        # segments is a list of segment metadata dicts, oldest first.
        self._segments = []

        self._load_segments()
        self._recover_from_wal()
        self._wal = open(self._wal_path, "a", encoding="utf-8")

    # ------------------------------------------------------------------
    # Segment discovery / index loading
    # ------------------------------------------------------------------
    def _segment_data_path(self, seg_id):
        return os.path.join(self.path, "segment-%08d.dat" % seg_id)

    def _segment_index_path(self, seg_id):
        return os.path.join(self.path, "segment-%08d.idx" % seg_id)

    def _load_segments(self):
        self._segments = []
        pattern = os.path.join(self.path, "segment-*.dat")
        seg_ids = []
        for data_file in glob.glob(pattern):
            match = re.search(r"segment-(\d+)\.dat$", data_file)
            if match:
                seg_ids.append(int(match.group(1)))
        for seg_id in sorted(seg_ids):
            self._segments.append(self._load_one_segment(seg_id))

    def _load_one_segment(self, seg_id):
        index_path = self._segment_index_path(seg_id)
        with open(index_path, "r", encoding="utf-8") as handle:
            index = json.load(handle)
        # index is a list of [key, offset]; keep keys and offsets split for bisect.
        keys = [entry[0] for entry in index]
        offsets = [entry[1] for entry in index]
        return {
            "id": seg_id,
            "data": self._segment_data_path(seg_id),
            "keys": keys,
            "offsets": offsets,
        }

    def _next_segment_id(self):
        if not self._segments:
            return 1
        return self._segments[-1]["id"] + 1

    # ------------------------------------------------------------------
    # Write-ahead log recovery
    # ------------------------------------------------------------------
    def _recover_from_wal(self):
        if not os.path.exists(self._wal_path):
            return
        with open(self._wal_path, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    key, value = _decode(line)
                except json.JSONDecodeError:
                    # A torn tail record from a crash mid-write is discarded.
                    break
                self._memtable[key] = value

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def put(self, key, value):
        """Insert or update ``key`` with ``value``."""
        if not isinstance(key, str):
            raise TypeError("keys must be str")
        with self._lock:
            self._wal.write(_encode(key, value))
            self._wal.flush()
            os.fsync(self._wal.fileno())
            self._memtable[key] = value
            if len(self._memtable) >= self.memtable_limit:
                self._flush_memtable()

    def get(self, key, default=None):
        """Return the value for ``key`` or ``default`` if absent/deleted."""
        with self._lock:
            if key in self._memtable:
                value = self._memtable[key]
                return default if value is _TOMBSTONE else value
            # Search segments newest to oldest.
            for segment in reversed(self._segments):
                found, value = self._search_segment(segment, key)
                if found:
                    return default if value is _TOMBSTONE else value
            return default

    def delete(self, key):
        """Delete ``key`` by writing a tombstone."""
        with self._lock:
            self._wal.write(_encode(key, _TOMBSTONE))
            self._wal.flush()
            os.fsync(self._wal.fileno())
            self._memtable[key] = _TOMBSTONE
            if len(self._memtable) >= self.memtable_limit:
                self._flush_memtable()

    def __contains__(self, key):
        sentinel = object()
        return self.get(key, sentinel) is not sentinel

    def scan(self, start=None, end=None):
        """Yield (key, value) pairs in sorted key order.

        The optional ``start`` (inclusive) and ``end`` (exclusive) bounds
        restrict the range. Deleted keys are omitted.
        """
        with self._lock:
            merged = {}
            # Oldest data first so newer writes overwrite older ones.
            for segment in self._segments:
                for key, value in self._iter_segment(segment):
                    merged[key] = value
            for key, value in self._memtable.items():
                merged[key] = value
        for key in sorted(merged):
            if start is not None and key < start:
                continue
            if end is not None and key >= end:
                continue
            value = merged[key]
            if value is _TOMBSTONE:
                continue
            yield key, value

    def stats(self):
        """Return a dictionary describing the current on-disk state."""
        with self._lock:
            total_index_entries = sum(len(s["keys"]) for s in self._segments)
            wal_size = os.path.getsize(self._wal_path) if os.path.exists(self._wal_path) else 0
            return {
                "memtable_entries": len(self._memtable),
                "segments": len(self._segments),
                "segment_ids": [s["id"] for s in self._segments],
                "sparse_index_entries": total_index_entries,
                "wal_bytes": wal_size,
                "live_keys": sum(1 for _ in self.scan()),
            }

    def close(self):
        with self._lock:
            if not self._wal.closed:
                self._wal.flush()
                os.fsync(self._wal.fileno())
                self._wal.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    # ------------------------------------------------------------------
    # Flushing and segment reads
    # ------------------------------------------------------------------
    def _flush_memtable(self):
        """Write the memtable to a new immutable segment and reset the WAL."""
        if not self._memtable:
            return
        seg_id = self._next_segment_id()
        data_path = self._segment_data_path(seg_id)
        index_path = self._segment_index_path(seg_id)

        keys = []
        offsets = []
        offset = 0
        with open(data_path, "w", encoding="utf-8") as handle:
            for i, key in enumerate(sorted(self._memtable)):
                value = self._memtable[key]
                record = _encode(key, value)
                if i % self.sparse_interval == 0:
                    keys.append(key)
                    offsets.append(offset)
                handle.write(record)
                offset += len(record.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())

        with open(index_path, "w", encoding="utf-8") as handle:
            json.dump(list(zip(keys, offsets)), handle)
            handle.flush()
            os.fsync(handle.fileno())

        self._segments.append({
            "id": seg_id,
            "data": data_path,
            "keys": keys,
            "offsets": offsets,
        })

        # The data is now durable in the segment, so the WAL can be truncated.
        self._memtable = {}
        self._wal.close()
        self._wal = open(self._wal_path, "w", encoding="utf-8")
        self._wal.flush()
        os.fsync(self._wal.fileno())

    def _search_segment(self, segment, target):
        """Look up ``target`` inside one segment using the sparse index.

        Returns (found, value). ``found`` distinguishes a stored tombstone
        from a key that is simply not present in this segment.
        """
        keys = segment["keys"]
        if not keys:
            return False, None
        # Find the rightmost sparse key that is <= target.
        pos = bisect.bisect_right(keys, target) - 1
        if pos < 0:
            return False, None
        start_offset = segment["offsets"][pos]
        with open(segment["data"], "r", encoding="utf-8") as handle:
            handle.seek(start_offset)
            for line in handle:
                key, value = _decode(line)
                if key == target:
                    return True, value
                if key > target:
                    break
        return False, None

    def _iter_segment(self, segment):
        with open(segment["data"], "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    yield _decode(line)

    # ------------------------------------------------------------------
    # Compaction
    # ------------------------------------------------------------------
    def compact(self):
        """Merge all segments into one, dropping tombstones and stale keys.

        The current memtable is flushed first so that every write is included.
        Returns the number of live keys written to the merged segment.
        """
        with self._lock:
            self._flush_memtable()
            if not self._segments:
                return 0

            merged = {}
            # Oldest first so newer segments overwrite older values.
            for segment in self._segments:
                for key, value in self._iter_segment(segment):
                    merged[key] = value

            live = {k: v for k, v in merged.items() if v is not _TOMBSTONE}

            new_id = self._next_segment_id()
            data_path = self._segment_data_path(new_id)
            index_path = self._segment_index_path(new_id)

            keys = []
            offsets = []
            offset = 0
            with open(data_path, "w", encoding="utf-8") as handle:
                for i, key in enumerate(sorted(live)):
                    record = _encode(key, live[key])
                    if i % self.sparse_interval == 0:
                        keys.append(key)
                        offsets.append(offset)
                    handle.write(record)
                    offset += len(record.encode("utf-8"))
                handle.flush()
                os.fsync(handle.fileno())

            with open(index_path, "w", encoding="utf-8") as handle:
                json.dump(list(zip(keys, offsets)), handle)
                handle.flush()
                os.fsync(handle.fileno())

            old_segments = self._segments
            self._segments = [{
                "id": new_id,
                "data": data_path,
                "keys": keys,
                "offsets": offsets,
            }]

            for segment in old_segments:
                self._remove_segment_files(segment["id"])

            return len(live)

    def _remove_segment_files(self, seg_id):
        for path in (self._segment_data_path(seg_id), self._segment_index_path(seg_id)):
            try:
                os.remove(path)
            except OSError:
                pass
