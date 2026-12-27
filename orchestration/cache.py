import hashlib
import threading
import time
from collections import OrderedDict


class TTLCache:
    """Small LRU cache with a time to live. Values are only stored for read-only answers."""

    def __init__(self, maxsize: int = 256, ttl_seconds: int = 900):
        self.maxsize = maxsize
        self.ttl = ttl_seconds
        self._data: OrderedDict[str, tuple[float, dict]] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: str):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return None
            expires, value = item
            if time.time() > expires:
                self._data.pop(key, None)
                return None
            self._data.move_to_end(key)
            return value

    def set(self, key: str, value: dict) -> None:
        with self._lock:
            self._data[key] = (time.time() + self.ttl, value)
            self._data.move_to_end(key)
            while len(self._data) > self.maxsize:
                self._data.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()


CACHE = TTLCache()


def cache_key(user_id: str, query: str) -> str:
    raw = f"{user_id}\x00{query}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
