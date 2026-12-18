"""天气查询 Skill（无 Key 时返回演示数据）。"""
from __future__ import annotations

from typing import Any

import httpx

from cloud.config import settings


def get_current_weather(location: str) -> dict[str, Any]:
    # 演示：无第三方 Key 时返回稳定 mock，保证 Agent 链路可跑通
    if not settings.llm_api_key:
        return {
            "ok": True,
            "location": location,
            "weather": "晴",
            "temperature": "26°C",
            "source": "mock",
            "message": f"{location} 今日晴，约 26°C（演示数据）",
        }
    try:
        # 占位：可替换为真实天气 API
        httpx.get("https://httpbin.org/get", params={"q": location}, timeout=5.0)
        return {
            "ok": True,
            "location": location,
            "weather": "多云",
            "temperature": "24°C",
            "source": "stub",
            "message": f"{location} 多云，约 24°C",
        }
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc), "message": f"天气查询失败：{exc}"}
