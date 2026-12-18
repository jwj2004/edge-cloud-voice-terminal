# ESP32 / FreeRTOS 端侧骨架说明

本目录给出与简历描述对齐的状态机与 MQTT 主题约定，便于在 Arduino / ESP-IDF 工程中落地。

## 状态机

```
IDLE --(唤醒词)--> LISTENING --(VAD end)--> UPLOADING
  ^                                         |
  |                                         v
  +------------- SPEAKING <---- DOWNLINK_CMD / TTS
```

## MQTT 主题

- 上行：`edge/{device_id}/uplink`  JSON：`{type, audio_url|image_b64, ts}`
- 下行：`edge/{device_id}/downlink` JSON：`{type, text, target, value}`

## OTA

云端提供固件 URL 后，端侧在 `IDLE` 状态拉取并校验 CRC，写入 OTA 分区后重启。
