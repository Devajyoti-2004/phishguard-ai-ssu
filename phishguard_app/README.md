# PhishGuard AI — Real-Time Phishing URL, Email & QR-Scam Shield

**Seacom Skills University | B.Tech CSE (7th Semester Project)**  
**Team:** Devajyoti Ghosh (`1110300423006`), Arsil Azim Shaikh (`1110300423004`), Sumon Ghosh (`1110300423021`)

---

## Project Structure

- `backend/features.py` — 24-feature lexical, structural, TLS, and DOM-cue extractor + deterministic guardrails.
- `backend/train_and_eval.py` — Dataset builder, model training (Logistic Regression, Random Forest, TF-IDF NLP, XGBoost), hybrid fusion evaluation, and CPU latency benchmarking.
- `backend/engine.py` — Thread-safe LRU cache + hybrid risk scorer (`0.60·P_URL + 0.30·P_Text + 0.10·S_Heur`) + Top-3 explainable reasons.
- `backend/db.py` — Privacy-preserving SQLite telemetry store (`SHA-256` URL hashes) and domain allowlist.
- `backend/app.py` — FastAPI REST server (`/api/v1/analyze`, `/api/v1/history`, `/api/v1/allowlist`, `/api/v1/stats`) + Dark Cyber-Glass Web Dashboard (`/`).
- `extension/` — Load-unpacked **Chrome Manifest V3 Extension** (`popup.html`, `popup.js`, `content.js`) with offline lexical fallback.
- `android_app/` — Native **Android Studio Kotlin** wrapper (`ACTION_SEND` / `ACTION_VIEW` Share Intent + `LocalPhishGuard.kt`).
- `run_lan.ps1` — One-command LAN launcher exposing the installable **Android PWA** (`manifest.webmanifest`, `sw.js`, QR scanner, Web Share Target) on Wi-Fi.
- `tests/test_phishguard.py` — Automated Pytest unit, integration, Android PWA, and latency tests.

---

## How to Run (Step-by-Step)

### 1. Train & Benchmark Models
```powershell
cd C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\phishguard_app\backend
..\.venv\Scripts\python.exe train_and_eval.py
```

### 2. Start FastAPI Server & Web Dashboard
```powershell
cd C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\phishguard_app\backend
..\.venv\Scripts\uvicorn.exe app:app --host 127.0.0.1 --port 8000
```
Open **http://127.0.0.1:8000** in Chrome/Edge to use the Live Scanner & Threat Dashboard (and `/docs` for Swagger API docs).

### 3. Load Chrome Extension (Manifest V3)
1. Open `chrome://extensions` in Chrome or Edge.
2. Enable **Developer mode** (top right).
3. Click **Load unpacked** and select:  
   `C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\phishguard_app\extension`
4. Visit any webpage and click the **PhishGuard AI** extension icon!

### 4. Run Automated Tests
```powershell
cd C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\phishguard_app
.\.venv\Scripts\pytest.exe -v
```
