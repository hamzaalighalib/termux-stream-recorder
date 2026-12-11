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

---

## Installation (Termux)

1. Update packages and install Python and `cloudflared`:
   ```bash
   pkg update && pkg upgrade -y
   pkg install python cloudflared -y
