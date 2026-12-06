"""Process-local limits for the single-worker synthetic demo."""

from dataclasses import dataclass
from math import ceil
from threading import BoundedSemaphore, Lock
from time import monotonic


@dataclass(frozen=True)
class Quota:
    remaining: int
    reset_in: int


class DemoLimits:
    searches = 10
    window = 15 * 60
    max_clients = 10_000

    def __init__(self) -> None:
        self.search_slots = BoundedSemaphore(2)
        self._lock = Lock()
        self._clients: dict[str, tuple[int, float]] = {}
        self._cleanup_at = 0.0

    def quota(self, client: str, *, consume: bool = False) -> Quota:
        with self._lock:
            now = monotonic()
            if now >= self._cleanup_at:
                self._clients = {
                    key: entry for key, entry in self._clients.items() if entry[1] > now
                }
                self._cleanup_at = now + 30

            used, expires = self._clients.get(client, (0, now + self.window))
            if expires <= now:
                used, expires = 0, now + self.window
            if client not in self._clients and len(self._clients) >= self.max_clients:
                return Quota(0, max(1, ceil(self._cleanup_at - now)))

            remaining = self.searches - used
            if consume and remaining:
                self._clients[client] = (used + 1, expires)
            return Quota(remaining, ceil(expires - now))
