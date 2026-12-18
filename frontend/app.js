const $ = (id) => document.getElementById(id);

function escapeHtml(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll("\n", "<br/>");
}

function addLog(role, text, meta) {
  const el = document.createElement("div");
  el.className = "bubble " + role;
  el.innerHTML = `<div>${escapeHtml(text)}</div>` + (meta ? `<div class="meta">${escapeHtml(meta)}</div>` : "");
  $("log").appendChild(el);
  $("log").scrollTop = $("log").scrollHeight;
}

async function health() {
  try {
    const d = await (await fetch("/api/health")).json();
    $("health").textContent = `${d.mqtt_broker || "local_bus"} · ${d.llm_enabled ? "LLM" : "规则"}`;
    $("health").classList.add("ok");
  } catch {
    $("health").textContent = "服务未连接";
  }
}

function renderDevice(st) {
  const lamp = !!st.lamp;
  const ac = !!st.ac;
  $("lampState").textContent = lamp ? "开" : "关";
  $("acState").textContent = ac ? "开" : "关";
  $("lampGauge").classList.toggle("on", lamp);
  $("acGauge").classList.toggle("on", ac);
}

async function refreshDevice() {
  const id = $("deviceId").value.trim() || "desk-01";
  const st = await (await fetch("/api/devices/" + id)).json();
  renderDevice(st);
}

async function sendChat(text) {
  const device_id = $("deviceId").value.trim() || "desk-01";
  addLog("user", text);
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ device_id, text }),
  });
  const d = await res.json();
  if (!res.ok) throw new Error(d.detail || "失败");
  addLog("bot", d.reply || JSON.stringify(d), `mode=${d.mode || "-"}`);
  await refreshDevice();
}

$("chatForm").onsubmit = async (e) => {
  e.preventDefault();
  const text = $("text").value.trim();
  if (!text) return;
  $("text").value = "";
  try {
    await sendChat(text);
  } catch (err) {
    addLog("bot", "错误：" + err.message);
  }
};

document.querySelectorAll(".quick button").forEach((b) => {
  b.onclick = () => sendChat(b.dataset.cmd).catch((err) => addLog("bot", String(err)));
});

$("refreshDevice").onclick = () => refreshDevice().catch(console.error);

$("asrBtn").onclick = async () => {
  const file = $("audioFile").files && $("audioFile").files[0];
  if (!file) return alert("请选择音频文件");
  const fd = new FormData();
  fd.append("device_id", $("deviceId").value.trim() || "desk-01");
  fd.append("audio", file);
  const res = await fetch("/api/asr", { method: "POST", body: fd });
  const d = await res.json();
  addLog("bot", `ASR: ${d.asr?.text || ""}\n${d.agent?.reply || ""}`, d.asr?.engine || "");
  await refreshDevice();
};

const drop = $("drop");
drop.onclick = () => $("imageFile").click();
drop.ondragover = (e) => {
  e.preventDefault();
  drop.classList.add("drag");
};
drop.ondragleave = () => drop.classList.remove("drag");
drop.ondrop = (e) => {
  e.preventDefault();
  drop.classList.remove("drag");
  if (e.dataTransfer.files[0]) {
    $("imageFile").files = e.dataTransfer.files;
    showPreview(e.dataTransfer.files[0]);
  }
};
$("imageFile").onchange = () => {
  const f = $("imageFile").files[0];
  if (f) showPreview(f);
};
function showPreview(file) {
  $("preview").src = URL.createObjectURL(file);
  $("preview").hidden = false;
  $("dropText").textContent = file.name;
}

$("visionBtn").onclick = async () => {
  const file = $("imageFile").files && $("imageFile").files[0];
  if (!file) return alert("请先选择图片");
  const fd = new FormData();
  fd.append("device_id", $("deviceId").value.trim() || "desk-01");
  fd.append("question", $("question").value.trim() || "描述这张图片");
  fd.append("image", file);
  const res = await fetch("/api/vision", { method: "POST", body: fd });
  const d = await res.json();
  $("visionMsg").textContent = JSON.stringify(d, null, 2);
  if (d.follow?.reply) addLog("bot", d.follow.reply, "vision-follow");
  await refreshDevice();
};

$("ttsBtn").onclick = async () => {
  const text = $("ttsText").value.trim();
  const res = await fetch("/api/tts?text=" + encodeURIComponent(text));
  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let buf = "";
  let out = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    const lines = buf.split("\n");
    buf = lines.pop() || "";
    for (const line of lines) {
      if (!line.trim()) continue;
      const chunk = JSON.parse(line);
      out += `[#${chunk.index}] ${chunk.text}\n`;
    }
    $("ttsMsg").textContent = out;
  }
};

addLog("bot", "终端已连接。可说「开灯」「深圳天气」，或上传图片做视觉问答。");
refreshDevice().catch(() => {});
health();
setInterval(health, 12000);
