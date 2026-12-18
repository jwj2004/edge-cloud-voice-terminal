"""端侧 Vosk 唤醒 + WebRTC-VAD 端点检测骨架（无模型时退化为能量阈值）。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VadConfig:
    energy_threshold: float = 500.0
    min_speech_ms: int = 300
    max_silence_ms: int = 800


class EnergyVAD:
    """WebRTC-VAD 不可用时的轻量替代，便于演示端点检测逻辑。"""

    def __init__(self, cfg: VadConfig | None = None) -> None:
        self.cfg = cfg or VadConfig()
        self._speech_ms = 0
        self._silence_ms = 0
        self.in_speech = False

    def feed(self, frame_energy: float, frame_ms: int = 20) -> str:
        if frame_energy >= self.cfg.energy_threshold:
            self._speech_ms += frame_ms
            self._silence_ms = 0
            if not self.in_speech and self._speech_ms >= self.cfg.min_speech_ms:
                self.in_speech = True
                return "speech_start"
            return "speech"
        self._silence_ms += frame_ms
        self._speech_ms = 0
        if self.in_speech and self._silence_ms >= self.cfg.max_silence_ms:
            self.in_speech = False
            return "speech_end"
        return "silence"


def detect_wakeword(text: str, keyword: str = "你好小助手") -> bool:
    """Vosk 离线唤醒占位：实际部署时替换为 Vosk Grammar / KWS。"""
    return keyword in (text or "")
