/*
 * ESP32 FreeRTOS 风格交互状态机伪代码（非完整可烧录工程）
 * 实际项目中拆到 app_main / mqtt_task / audio_task。
 */
typedef enum {
  ST_IDLE = 0,
  ST_LISTENING,
  ST_UPLOADING,
  ST_SPEAKING
} terminal_state_t;

volatile terminal_state_t g_state = ST_IDLE;

void on_wakeword(void) {
  if (g_state == ST_IDLE) {
    g_state = ST_LISTENING;
    /* start I2S capture + VAD */
  }
}

void on_vad_speech_end(void) {
  if (g_state == ST_LISTENING) {
    g_state = ST_UPLOADING;
    /* mqtt_publish uplink audio chunk */
  }
}

void on_mqtt_downlink(const char *json) {
  /* parse device_control / chat_reply / tts */
  g_state = ST_SPEAKING;
  /* play pcm / drive GPIO relay */
  g_state = ST_IDLE;
}
