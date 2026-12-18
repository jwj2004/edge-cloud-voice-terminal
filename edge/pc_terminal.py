"""PC 端模拟终端：文本上行 + 订阅本地下行（也可轮询云端 API）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

API = "http://127.0.0.1:8200"
DEVICE_ID = "desk-01"


def main() -> None:
    print(f"PC 模拟终端 device_id={DEVICE_ID}")
    print("输入指令（开灯/关灯/天气/状态），空行退出。需先启动云端 uvicorn cloud.main:app --port 8200\n")
    client = httpx.Client(timeout=60.0)
    while True:
        try:
            text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not text:
            break
        try:
            resp = client.post(f"{API}/api/chat", json={"device_id": DEVICE_ID, "text": text})
            resp.raise_for_status()
            data = resp.json()
            print("云端:", data.get("reply"))
            if data.get("tool_results"):
                print("工具:", json.dumps(data["tool_results"], ensure_ascii=False))
            st = client.get(f"{API}/api/devices/{DEVICE_ID}").json()
            print("设备影子:", st)
        except Exception as exc:  # noqa: BLE001
            print("错误:", exc)


if __name__ == "__main__":
    main()
