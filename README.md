# Termux Live Stream Recorder

A lightweight Python (`FastAPI` + `WebSockets`) web server designed to run on Android via **Termux**. It serves a browser-based camera and microphone recorder that streams **5-second binary video chunks** over WebSockets and appends them directly into a `.webm` file on the server.

At startup, the script prints:
- **Localhost URL** (`http://localhost:8000`)
- **LAN IP URL** (`http://<your-local-ip>:8000`)
- **Public HTTPS Internet URL** (`https://....trycloudflare.com` via Cloudflare Tunnel, which also satisfies browser HTTPS requirements for camera/microphone access over the internet)

---

## Features
- Browser camera and microphone capture via `MediaRecorder` (`5000ms` intervals).
- Real-time binary chunk streaming over WebSockets (`ws://` / `wss://`).
- Append-mode `.webm` saving (`recordings/rec_YYYYMMDD_HHMMSS.webm`) so earlier chunks stay saved even if a connection drops.
- Automatic Localhost, LAN IP, and Cloudflare Quick Tunnel URL output.
- Built-in footer credit and educational-use disclaimer.

---

## Installation (Termux)

1. Update packages and install Python, Git, and `cloudflared`:
   ```bash
   pkg update && pkg upgrade -y
   pkg install python git cloudflared -y
   ```

2. Clone the repository and enter the project folder:
   ```bash
   git clone https://github.com/hamzaalighalib/termux-stream-recorder.git
   cd termux-stream-recorder
   ```

3. Install Python dependencies:
   ```bash
   pip install --upgrade pip
   pip install fastapi uvicorn websockets
   ```

4. *(Optional)* Grant storage permission if you want to access or move recordings to phone storage:
   ```bash
   termux-setup-storage
   ```

---

## Usage

1. Run the server:
   ```bash
   python server.py
   ```
2. Open one of the printed URLs in your browser:
   - **Localhost** (`http://localhost:8000`) on the same device.
   - **LAN IP** (`http://<your-local-ip>:8000`) on devices connected to the same Wi-Fi/hotspot.
   - **Public HTTPS** (`https://....trycloudflare.com`) for remote internet access and HTTPS camera/microphone permissions.
3. Allow **Camera** and **Microphone** permissions in the browser and tap **Start Recording**.
4. Saved `.webm` files will be stored inside the `recordings/` folder.

---

## Practical Notes
- **Keep Termux Active:** Tap **Acquire wakelock** in the Termux notification drawer so Android does not pause the server or tunnel while recording.
- **HTTPS Requirement:** Browsers require `https://` or `localhost` to access the camera and microphone.
- **Temporary Tunnel URLs:** Free `trycloudflare.com` URLs change each time you restart the server and are intended for learning and testing.

---

## Credits & Disclaimer

Developed by **Dev Hamza Ali Ghalib** — For educational purposes only. Any misuse is not our responsibility.

You are solely responsible for obtaining explicit consent and complying with all applicable privacy and recording laws before capturing audio or video. The author is not responsible or liable for any unauthorized recording, misuse, or unlawful activity carried out using this software.
