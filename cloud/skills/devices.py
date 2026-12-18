"""设备控制 Skill。"""
from __future__ import annotations

from typing import Any

from cloud.bus import bus
from cloud.mqtt_bridge import publish_downlink


def control_device(device_id: str, action: str, target: str = "lamp") -> dict[str, Any]:
    """开关灯/空调等。action: on/off/toggle；target: lamp/ac。"""
    state = bus.get_device(device_id)
    key = "lamp" if target == "lamp" else "ac"
    if action == "on":
        state[key] = True
    elif action == "off":
        state[key] = False
    else:
        state[key] = not bool(state.get(key))
    result = publish_downlink(
        device_id,
        {
            "type": "device_control",
            "target": key,
            "value": state[key],
            "state": {key: state[key]},
        },
    )
    return {
        "ok": True,
        "device_id": device_id,
        "state": bus.get_device(device_id),
        "downlink": result,
        "message": f"已将 {device_id} 的 {key} 设为 {'开' if state[key] else '关'}",
    }


def get_device_status(device_id: str) -> dict[str, Any]:
    return {"ok": True, "device": bus.get_device(device_id)}
