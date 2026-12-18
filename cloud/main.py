"""端云协同云端 API 入口。"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from cloud.agent import run_agent
from cloud.bus import bus
from cloud.config import BASE_DIR, SESSION_DIR, UPLOAD_DIR, settings
from cloud.mqtt_bridge import publish_downlink, start_mqtt
from cloud.vision import vision_qa
from cloud.voice import asr_transcribe, tts_stream

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cloud")

FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatIn(BaseModel):
    device_id: str = "desk-01"
    text: str = Field(..., min_length=1)
    session_id: str | None = None


class UplinkIn(BaseModel):
    device_id: str
    type: str = "event"
    payload: dict[str, Any] = Field(default_factory=dict)


@app.on_event("startup")
def _startup() -> None:
    start_mqtt()
    logger.info("%s ready on :%s", settings.app_name, settings.port)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "app": settings.app_name,
        "docs": "/docs",
        "ui": "/",
        "llm_enabled": settings.llm_enabled,
        "mqtt_broker": settings.mqtt_broker or "local_bus",
        "status": "ok",
    }


@app.post("/api/chat")
def chat(body: ChatIn) -> dict[str, Any]:
    result = run_agent(body.text, body.device_id)
    sid = body.session_id or body.device_id
    path = SESSION_DIR / f"{sid}.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"user": body.text, **result}, ensure_ascii=False) + "\n")
    # 同步把语音回复元数据经下行通道推给终端
    publish_downlink(
        body.device_id,
        {"type": "chat_reply", "text": result.get("reply", ""), "mode": result.get("mode")},
    )
    return {"device_id": body.device_id, **result}


@app.post("/api/asr")
async def asr(device_id: str = Form("desk-01"), audio: UploadFile = File(...)) -> dict[str, Any]:
    raw = await audio.read()
    asr_out = asr_transcribe(raw, audio.filename or "audio.wav")
    agent_out = run_agent(asr_out.get("text") or "", device_id)
    return {"asr": asr_out, "agent": agent_out}


@app.get("/api/tts")
def tts(text: str) -> StreamingResponse:
    def gen():
        for chunk in tts_stream(text):
            yield json.dumps(chunk, ensure_ascii=False) + "\n"

    return StreamingResponse(gen(), media_type="application/x-ndjson")


@app.post("/api/vision")
async def vision(
    device_id: str = Form("desk-01"),
    question: str = Form("描述这张图片"),
    image: UploadFile = File(...),
) -> dict[str, Any]:
    raw = await image.read()
    save = UPLOAD_DIR / f"{device_id}_{image.filename or 'frame.jpg'}"
    Path(save).write_bytes(raw)
    qa = vision_qa(raw, question)
    # 若问题含控制意图，再走 Agent
    follow = None
    if any(k in question for k in ("开", "关", "灯", "空调")):
        follow = run_agent(question, device_id)
    publish_downlink(device_id, {"type": "vision_reply", "answer": qa.get("answer"), "follow": follow})
    return {"device_id": device_id, "vision": qa, "follow": follow}


@app.get("/api/devices/{device_id}")
def device_status(device_id: str) -> dict[str, Any]:
    return bus.get_device(device_id)


@app.post("/api/uplink")
def uplink(body: UplinkIn) -> dict[str, Any]:
    bus.publish(f"edge/{body.device_id}/uplink", body.model_dump())
    return {"ok": True}


@app.post("/api/devices/{device_id}/control")
def control(device_id: str, action: str = "toggle", target: str = "lamp") -> dict[str, Any]:
    from cloud.skills.devices import control_device

    return control_device(device_id=device_id, action=action, target=target)


app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
