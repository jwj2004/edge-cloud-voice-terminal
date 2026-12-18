"""流式语音链路 stub：SenseVoice ASR + CosyVoice2 TTS 接口形态。"""
from __future__ import annotations

import base64
from typing import Any, Iterator


def asr_transcribe(audio_bytes: bytes, filename: str = "audio.wav") -> dict[str, Any]:
    """无 SenseVoice 运行时返回提示；有真实服务时可替换为流式识别。"""
    if not audio_bytes:
        return {"text": "", "ok": False, "engine": "sensevoice-stub"}
    # 演示：无法真正解码时提示用户改用文本接口
    return {
        "ok": True,
        "engine": "sensevoice-stub",
        "text": "打开台灯",
        "note": f"已接收音频 {filename}（{len(audio_bytes)} bytes），演示默认转写为「打开台灯」",
    }


def tts_stream(text: str) -> Iterator[dict[str, Any]]:
    """分段推流 stub：将文本切成块，模拟 CosyVoice2 首包低时延。"""
    chunks = [text[i : i + 12] for i in range(0, max(len(text), 1), 12)] or [text]
    for i, chunk in enumerate(chunks):
        fake_pcm = base64.b64encode(chunk.encode("utf-8")).decode("ascii")
        yield {
            "index": i,
            "text": chunk,
            "audio_b64": fake_pcm,
            "final": i == len(chunks) - 1,
            "engine": "cosyvoice2-stub",
        }
