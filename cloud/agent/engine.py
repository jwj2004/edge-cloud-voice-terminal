"""Agent 调度：规则路由 + 可选 LLM Function Calling。"""
from __future__ import annotations

import json
import re
from typing import Any

from cloud.agent.registry import FUNCTION_MAPPER, TOOLS
from cloud.config import settings


def _rule_route(text: str, device_id: str) -> dict[str, Any] | None:
    t = text.strip()
    if re.search(r"(开灯|打开.*灯|灯.*开)", t):
        return FUNCTION_MAPPER["control_device"](device_id=device_id, action="on", target="lamp")
    if re.search(r"(关灯|关闭.*灯|灯.*关)", t):
        return FUNCTION_MAPPER["control_device"](device_id=device_id, action="off", target="lamp")
    if re.search(r"(开空调|打开空调)", t):
        return FUNCTION_MAPPER["control_device"](device_id=device_id, action="on", target="ac")
    if re.search(r"(关空调|关闭空调)", t):
        return FUNCTION_MAPPER["control_device"](device_id=device_id, action="off", target="ac")
    if "状态" in t or "设备" in t and ("查" in t or "看" in t):
        return FUNCTION_MAPPER["get_device_status"](device_id=device_id)
    m = re.search(r"([\u4e00-\u9fa5]{2,8})(天气|气温)", t)
    if m or "天气" in t:
        loc = m.group(1) if m else "深圳"
        return FUNCTION_MAPPER["get_current_weather"](location=loc)
    return None


def _llm_chat(text: str, device_id: str) -> dict[str, Any]:
    from openai import OpenAI

    client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
    messages = [
        {
            "role": "system",
            "content": (
                "你是办公语音终端云端助手。优先用工具完成设备控制与天气查询。"
                f"当前 device_id={device_id}。用简洁中文回复用户。"
            ),
        },
        {"role": "user", "content": text},
    ]
    first = client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )
    msg = first.choices[0].message
    tool_results: list[dict[str, Any]] = []
    if msg.tool_calls:
        messages.append(msg)
        for call in msg.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments or "{}")
            if name == "control_device":
                args.setdefault("device_id", device_id)
            if name == "get_device_status":
                args.setdefault("device_id", device_id)
            fn = FUNCTION_MAPPER.get(name)
            result = fn(**args) if fn else {"ok": False, "error": f"unknown tool {name}"}
            tool_results.append({"name": name, "result": result})
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
        second = client.chat.completions.create(model=settings.llm_model, messages=messages)
        reply = second.choices[0].message.content or ""
    else:
        reply = msg.content or ""
    return {"reply": reply, "tool_results": tool_results, "mode": "llm"}


def run_agent(text: str, device_id: str = "desk-01") -> dict[str, Any]:
    ruled = _rule_route(text, device_id)
    if ruled is not None:
        return {
            "reply": ruled.get("message") or json.dumps(ruled, ensure_ascii=False),
            "tool_results": [ruled],
            "mode": "rule",
            "device": ruled.get("state") or ruled.get("device"),
        }
    if settings.llm_enabled:
        try:
            return _llm_chat(text, device_id)
        except Exception as exc:  # noqa: BLE001
            return {
                "reply": f"模型调用失败，已回退：我是端云协同助手，可说「开灯」「深圳天气」。错误：{exc}",
                "tool_results": [],
                "mode": "fallback",
            }
    return {
        "reply": "收到。可尝试：开灯 / 关灯 / 开空调 / 深圳天气 / 查看设备状态。",
        "tool_results": [],
        "mode": "idle",
    }
