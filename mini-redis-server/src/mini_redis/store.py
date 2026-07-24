"""In-memory data store with key expiry.

The store keeps two dictionaries: one for values (strings or lists) and one for
absolute expiry timestamps. Expiry is enforced passively: any access checks the
deadline and drops the key if it has passed. The server may additionally call
``sweep_expired`` from a background task for active cleanup.
"""

import fnmatch
import time


class Store:
    def __init__(self, clock=time.monotonic):
        self._data = {}
        self._expires = {}
        self._clock = clock

    # -- expiry helpers ---------------------------------------------------
    def _expired(self, key):
        deadline = self._expires.get(key)
        return deadline is not None and deadline <= self._clock()

    def _drop_if_expired(self, key):
        if key in self._expires and self._expired(key):
            self._data.pop(key, None)
            self._expires.pop(key, None)
            return True
        return False

    def sweep_expired(self):
        """Actively remove every expired key. Returns the number removed."""
        now = self._clock()
        dead = [k for k, d in self._expires.items() if d <= now]
        for key in dead:
            self._data.pop(key, None)
            self._expires.pop(key, None)
        return len(dead)

    # -- generic key ops --------------------------------------------------
    def exists(self, key):
        self._drop_if_expired(key)
        return key in self._data

    def delete(self, key):
        self._drop_if_expired(key)
        existed = key in self._data
        self._data.pop(key, None)
        self._expires.pop(key, None)
        return existed

    def keys(self, pattern="*"):
        self.sweep_expired()
        return [k for k in self._data if fnmatch.fnmatchcase(k, pattern)]

    def type_of(self, key):
        self._drop_if_expired(key)
        if key not in self._data:
            return "none"
        return "list" if isinstance(self._data[key], list) else "string"

    def flushall(self):
        self._data.clear()
        self._expires.clear()

    # -- expiry management ------------------------------------------------
    def set_expiry(self, key, seconds):
        """Attach a relative TTL in seconds. Returns True if the key exists."""
        self._drop_if_expired(key)
        if key not in self._data:
            return False
        self._expires[key] = self._clock() + seconds
        return True

    def ttl(self, key):
        """Return remaining TTL in whole seconds.

        ``-2`` means the key does not exist, ``-1`` means it exists but has no
        expiry set (matching Redis semantics).
        """
        self._drop_if_expired(key)
        if key not in self._data:
            return -2
        if key not in self._expires:
            return -1
        remaining = self._expires[key] - self._clock()
        return max(0, int(round(remaining)))

    def persist_expiry(self, key):
        self._expires.pop(key, None)

    # -- string ops -------------------------------------------------------
    def get(self, key):
        self._drop_if_expired(key)
        value = self._data.get(key)
        if value is not None and isinstance(value, list):
            raise TypeError("WRONGTYPE")
        return value

    def set(self, key, value, expire_seconds=None):
        self._data[key] = value
        if expire_seconds is not None:
            self._expires[key] = self._clock() + expire_seconds
        else:
            self._expires.pop(key, None)

    def incrby(self, key, amount):
        self._drop_if_expired(key)
        current = self._data.get(key, b"0")
        if isinstance(current, list):
            raise TypeError("WRONGTYPE")
        try:
            number = int(current)
        except (ValueError, TypeError):
            raise ValueError("value is not an integer or out of range")
        number += amount
        self._data[key] = str(number).encode()
        return number

    def append(self, key, value):
        self._drop_if_expired(key)
        current = self._data.get(key, b"")
        if isinstance(current, list):
            raise TypeError("WRONGTYPE")
        if isinstance(current, str):
            current = current.encode()
        if isinstance(value, str):
            value = value.encode()
        new_value = current + value
        self._data[key] = new_value
        return len(new_value)

    # -- list ops ---------------------------------------------------------
    def _get_list(self, key, create=False):
        self._drop_if_expired(key)
        value = self._data.get(key)
        if value is None:
            if create:
                value = []
                self._data[key] = value
            return value
        if not isinstance(value, list):
            raise TypeError("WRONGTYPE")
        return value

    def lpush(self, key, values):
        lst = self._get_list(key, create=True)
        for v in values:
            lst.insert(0, v)
        return len(lst)

    def rpush(self, key, values):
        lst = self._get_list(key, create=True)
        lst.extend(values)
        return len(lst)

    def lrange(self, key, start, stop):
        lst = self._get_list(key)
        if lst is None:
            return []
        length = len(lst)
        if start < 0:
            start = max(length + start, 0)
        if stop < 0:
            stop = length + stop
        stop = min(stop, length - 1)
        if start > stop:
            return []
        return lst[start:stop + 1]

    def llen(self, key):
        lst = self._get_list(key)
        return len(lst) if lst else 0

    def lpop(self, key):
        lst = self._get_list(key)
        if not lst:
            return None
        value = lst.pop(0)
        if not lst:
            self.delete(key)
        return value

    def rpop(self, key):
        lst = self._get_list(key)
        if not lst:
            return None
        value = lst.pop()
        if not lst:
            self.delete(key)
        return value
