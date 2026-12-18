"""Function Calling / MCP 风格工具注册中心。"""
from __future__ import annotations

from typing import Any, Callable

from cloud.skills import control_device, get_current_weather, get_device_status

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "查询城市实时天气",
            "parameters": {
                "type": "object",
                "properties": {"location": {"type": "string"}},
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "control_device",
            "description": "控制终端设备（灯/空调开关）",
            "parameters": {
                "type": "object",
                "properties": {
                    "device_id": {"type": "string"},
                    "action": {"type": "string", "enum": ["on", "off", "toggle"]},
                    "target": {"type": "string", "enum": ["lamp", "ac"]},
                },
                "required": ["device_id", "action"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_device_status",
            "description": "查询终端设备当前状态",
            "parameters": {
                "type": "object",
                "properties": {"device_id": {"type": "string"}},
                "required": ["device_id"],
            },
        },
    },
]

FUNCTION_MAPPER: dict[str, Callable[..., Any]] = {
    "get_current_weather": get_current_weather,
    "control_device": control_device,
    "get_device_status": get_device_status,
}
