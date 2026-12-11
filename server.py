import os
import re
import socket
import subprocess
import threading
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI()
SAVE_DIR = "recordings"
os.makedirs(SAVE_DIR, exist_ok=True)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Live Stream Recorder</title>
  <style>
    body { font-family: sans-serif; background: #111; color: #fff; text-align: center; padding: 20px; }
    video { width: 100%; max-width: 480px; background: #000; border-radius: 10px; border: 2px solid #333; }
    button { padding: 12px 24px; font-size: 16px; margin: 10px; border: none; border-radius: 6px; cursor: pointer; }
    #startBtn { background: #e53935; color: white; }
    #stopBtn { background: #555; color: white; }
    #status { margin-top: 12px; color: #4caf50; font-weight: bold; }
    footer {
      margin-top: 32px;
      padding-top: 14px;
      border-top: 1px solid #2a2a2a;
      font-size: 13px;
      color: #aaa;
      line-height: 1.5;
    }
  </style>
</head>
<body>
  <h2>Live Camera & Mic Recorder</h2>
  <video id="preview" autoplay muted playsinline></video><br />
  <button id="startBtn">Start Recording</button>
  <button id="stopBtn" disabled>Stop</button>
  <div id="status">Ready</div>

  <footer>
    Developed by Dev Hamza Ali Ghalib — For educational purposes only. Any misuse is not our responsibility.
  </footer>

  <script>
    let mediaRecorder;
    let ws;
    let chunkCount = 0;

    const preview = document.getElementById("preview");
    const statusDiv = document.getElementById("status");
    const startBtn = document.getElementById("startBtn");
    const stopBtn = document.getElementById("stopBtn");

    startBtn.onclick = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
        preview.srcObject = stream;

        const protocol = location.protocol === "https:" ? "wss://" : "ws://";
        ws = new WebSocket(protocol + location.host + "/ws/record");

        ws.onopen = () => {
          chunkCount = 0;
          const options = MediaRecorder.isTypeSupported("video/webm;codecs=vp8,opus")
            ? { mimeType: "video/webm;codecs=vp8,opus" }
            : { mimeType: "video/webm" };

          mediaRecorder = new MediaRecorder(stream, options);

          mediaRecorder.ondataavailable = (event) => {
            if (event.data && event.data.size > 0 && ws.readyState === WebSocket.OPEN) {
              ws.send(event.data);
              chunkCount++;
              statusDiv.textContent = `Recording... Sent ${chunkCount} chunk(s) (${chunkCount * 5}s)`;
            }
          };

          mediaRecorder.start(5000);
          startBtn.disabled = true;
          stopBtn.disabled = false;
          statusDiv.textContent = "Recording started...";
        };

        ws.onerror = () => { statusDiv.textContent = "WebSocket error!"; };
        ws.onclose = () => { statusDiv.textContent = "Stream saved & connection closed."; };

      } catch (err) {
        statusDiv.textContent = "Camera/Mic error: " + err.message;
      }
    };

    stopBtn.onclick = () => {
      if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
        preview.srcObject.getTracks().forEach(track => track.stop());
      }
      setTimeout(() => { if (ws) ws.close(); }, 1000);
      startBtn.disabled = false;
      stopBtn.disabled = true;
    };
  </script>
</body>
</html>
"""

@app.get("/")
async def index():
    return HTMLResponse(HTML_PAGE)

@app.websocket("/ws/record")
async def record_endpoint(websocket: WebSocket):
    await websocket.accept()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(SAVE_DIR, f"rec_{timestamp}.webm")
    print(f"\n[+] New recording started -> {file_path}")

    try:
        with open(file_path, "ab") as f:
            while True:
                chunk = await websocket.receive_bytes()
                f.write(chunk)
                f.flush()
                print(f"    Saved chunk: {len(chunk) / 1024:.1f} KB")
    except WebSocketDisconnect:
        print(f"[✓] Recording finished & saved: {file_path}\n")

def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def start_cloudflare_tunnel(port):
    proc = subprocess.Popen(
        ["cloudflared", "tunnel", "--url", f"http://localhost:{port}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    for line in proc.stdout:
        match = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", line)
        if match:
            print(f"🌍 Internet (Public HTTPS): {match.group(0)}\n")
            break

if __name__ == "__main__":
    PORT = 8000
    lan_ip = get_lan_ip()

    print("=" * 50)
    print("🚀 Termux Live Recorder Server Starting...")
    print(f"🏠 Localhost : http://localhost:{PORT}")
    print(f"📡 LAN IP    : http://{lan_ip}:{PORT}")
    print("⏳ Generating public internet link via Cloudflare...")
    print("=" * 50)

    threading.Thread(target=start_cloudflare_tunnel, args=(PORT,), daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
