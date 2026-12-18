# 项目2：端云协同多模态智能语音终端系统

面向企业智能物联与办公硬件场景，采用「轻量端侧 + 云端大模型推理」架构：端侧负责音视频采集与离线唤醒，云端完成意图理解、多轮对话与视觉推理，经 MQTT 下发设备控制指令。

> 对应简历「项目2：端云协同多模态智能语音终端系统（2026.01 - 2026.06）」

## 技术栈

Python · FastAPI · DeepSeek · Qwen2.5-VL · MCP / Function Calling · SenseVoice · CosyVoice2 · Vosk · WebRTC-VAD · MQTT · ESP32（状态机骨架）· Docker

## 架构

```
端侧 ESP32 / PC 模拟终端
  ├─ Vosk 离线唤醒 + WebRTC-VAD 端点检测
  ├─ 麦克风 / 摄像头采集
  └─ MQTT 上行音频片段 / 图像
           ↓
云端 FastAPI Agent 中枢
  ├─ SenseVoice 流式 ASR（可替换为本地 stub）
  ├─ DeepSeek + Function Calling / MCP Skills
  ├─ Qwen2.5-VL 视觉问答
  ├─ CosyVoice2 流式 TTS
  └─ MQTT 下行控制指令 / 语音回复
           ↓
设备执行（灯光 / 空调 / 门锁等模拟）
```

## 快速启动

```bash
cd 项目2
pip install -r requirements.txt
copy .env.example .env
# 可选：填入 LLM_API_KEY / MQTT_BROKER

# 启动云端（需在 项目2 根目录，PYTHONPATH=.）
set PYTHONPATH=%cd%
uvicorn cloud.main:app --reload --port 8200

# 另开终端：PC 端模拟终端（麦克风可选，默认文本模式）
python edge/pc_terminal.py
```

- Web 前端：http://127.0.0.1:8200/
- API 文档：http://127.0.0.1:8200/docs

无真实 MQTT Broker 时，系统自动降级为进程内消息总线，仍可完整体验对话与设备控制闭环。

## 主要能力

1. **Agent 中枢与工具调度**：天气查询、设备开关、参数调整等 Skill；按意图自动选工具。
2. **视觉大模型 + IoT 联动**：上传图片做视觉问答；融合多模态生成控制指令并经 MQTT 下发。
3. **流式语音链路**：端侧 VAD/唤醒 stub；云端 ASR → Agent → TTS 分段推流接口。
4. **端侧业务编排**：`edge/esp32_sketch/` FreeRTOS 风格状态机伪代码；PC 模拟终端可联调。

## 演示

```bash
# 文本对话 + 开灯
curl -X POST http://127.0.0.1:8200/api/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"device_id\":\"desk-01\",\"text\":\"帮我打开办公区台灯\"}"

# 查看设备状态
curl http://127.0.0.1:8200/api/devices/desk-01

# 视觉问答（multipart）
curl -X POST http://127.0.0.1:8200/api/vision ^
  -F "device_id=desk-01" -F "question=桌上有什么" -F "image=@demo.jpg"
```

## 目录

| 路径 | 含义 |
|------|------|
| `cloud/` | FastAPI 云端：Agent、ASR/TTS、VL、MQTT |
| `cloud/agent/` | Function Calling 引擎与 Skill 注册 |
| `cloud/skills/` | 天气 / 设备控制等可复用能力 |
| `edge/pc_terminal.py` | PC 端模拟终端 |
| `edge/esp32_sketch/` | ESP32 状态机与 MQTT 伪代码 |
| `docker-compose.yml` | 云端 + Mosquitto |

## Docker

```bash
docker compose up -d --build
```
