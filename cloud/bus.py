"""进程内消息总线：无外部 MQTT 时仍可端云联调。"""
from __future__ import annotations

import threading
from collections import defaultdict
from typing import Any, Callable


class LocalBus:
    def __init__(self) -> None:
        self._subs: dict[str, list[Callable[[dict[str, Any]], None]]] = defaultdict(list)
        self._lock = threading.Lock()
        self.device_shadow: dict[str, dict[str, Any]] = {}

    def publish(self, topic: str, payload: dict[str, Any]) -> None:
        with self._lock:
            listeners = list(self._subs.get(topic, []))
            listeners += list(self._subs.get("*", []))
        for fn in listeners:
            try:
                fn(payload)
            except Exception:  # noqa: BLE001
                pass

    def subscribe(self, topic: str, callback: Callable[[dict[str, Any]], None]) -> None:
        with self._lock:
            self._subs[topic].append(callback)

    def set_device(self, device_id: str, state: dict[str, Any]) -> None:
        cur = self.device_shadow.setdefault(device_id, {"device_id": device_id, "lamp": False, "ac": False})
        cur.update(state)
        cur["device_id"] = device_id

    def get_device(self, device_id: str) -> dict[str, Any]:
        return self.device_shadow.get(device_id, {"device_id": device_id, "lamp": False, "ac": False})


bus = LocalBus()
