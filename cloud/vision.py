"""Qwen2.5-VL 视觉问答（无 Key 时做本地启发式描述）。"""
from __future__ import annotations

import io
from typing import Any

from PIL import Image

from cloud.config import settings


def vision_qa(image_bytes: bytes, question: str) -> dict[str, Any]:
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        w, h = img.size
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"无法解析图像: {exc}"}

    if settings.vl_api_key and settings.vl_base_url:
        try:
            import base64

            from openai import OpenAI

            b64 = base64.b64encode(image_bytes).decode("ascii")
            client = OpenAI(api_key=settings.vl_api_key, base_url=settings.vl_base_url)
            resp = client.chat.completions.create(
                model=settings.vl_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": question},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                            },
                        ],
                    }
                ],
            )
            answer = resp.choices[0].message.content or ""
            return {"ok": True, "answer": answer, "engine": "qwen-vl", "size": [w, h]}
        except Exception as exc:  # noqa: BLE001
            return {
                "ok": True,
                "answer": f"视觉模型调用失败，回退描述：图像约 {w}x{h}。问题「{question}」。错误：{exc}",
                "engine": "fallback",
                "size": [w, h],
            }

    return {
        "ok": True,
        "answer": f"本地启发式：收到 {w}x{h} 图像。针对「{question}」，请配置 VL_API_KEY 启用 Qwen2.5-VL。",
        "engine": "heuristic",
        "size": [w, h],
    }
