"""MQTT 桥接：有 Broker 则真实下发，否则走 LocalBus。"""
from __future__ import annotations

import json
import logging
from typing import Any

from cloud.bus import bus
from cloud.config import settings

logger = logging.getLogger("mqtt_bridge")

_client = None


def _on_connect(client, userdata, flags, reason_code, properties=None):  # noqa: ANN001
    logger.info("MQTT connected: %s", reason_code)
    client.subscribe("edge/+/uplink")


def _on_message(client, userdata, msg):  # noqa: ANN001
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
    except Exception:  # noqa: BLE001
        payload = {"raw": msg.payload.decode("utf-8", errors="ignore")}
    bus.publish(msg.topic, payload)


def start_mqtt() -> None:
    global _client
    if not settings.mqtt_broker:
        logger.info("未配置 MQTT_BROKER，使用进程内 LocalBus")
        return
    try:
        import paho.mqtt.client as mqtt

        _client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if settings.mqtt_username:
            _client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
        _client.on_connect = _on_connect
        _client.on_message = _on_message
        _client.connect(settings.mqtt_broker, settings.mqtt_port, 60)
        _client.loop_start()
        logger.info("MQTT 已连接 %s:%s", settings.mqtt_broker, settings.mqtt_port)
    except Exception as exc:  # noqa: BLE001
        logger.warning("MQTT 启动失败，降级 LocalBus: %s", exc)
        _client = None


def publish_downlink(device_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    topic = f"edge/{device_id}/downlink"
    bus.publish(topic, payload)
    bus.set_device(device_id, payload.get("state", {}))
    if _client is not None:
        _client.publish(topic, json.dumps(payload, ensure_ascii=False))
    return {"topic": topic, "payload": payload, "via": "mqtt" if _client else "local_bus"}
