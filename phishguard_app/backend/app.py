"""FastAPI inference gateway & Threat Analytics Web Dashboard for PhishGuard AI."""

from __future__ import annotations

import json
import os
from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from db import TelemetryDB
from engine import PhishGuardEngine

app = FastAPI(
    title="PhishGuard AI API",
    description="Real-Time Phishing URL, Email & QR-Scam Detection Microservice",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = PhishGuardEngine()
db = TelemetryDB()

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class AnalyzeRequest(BaseModel):
    url: str = Field(..., min_length=3, description="Target URL or decoded QR payload")
    page_text: str = Field(default="", description="Optional email snippet or webpage text")
    has_password_form: bool = Field(default=False)
    external_form_action: bool = Field(default=False)
    source: str = Field(default="web_dashboard")


class AnalyzeResponse(BaseModel):
    risk_score: int
    verdict: str
    confidence: float
    reasons: List[str]
    cache_hit: bool
    latency_ms: float
    branch_scores: dict


class AllowlistRequest(BaseModel):
    domain_or_url: str = Field(..., min_length=3)
    note: str = Field(default="User reported safe")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "phishguard-ai"}


@app.post("/api/v1/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    allowlisted = db.is_allowlisted(req.url)
    res = engine.analyze(
        url=req.url,
        page_text=req.page_text,
        has_password_form=req.has_password_form,
        external_form_action=req.external_form_action,
        allowlisted=allowlisted,
    )
    db.log_scan(
        url=req.url,
        risk_score=res["risk_score"],
        verdict=res["verdict"],
        latency_ms=res["latency_ms"],
        source=req.source,
        reasons=res["reasons"],
    )
    return AnalyzeResponse(**res)


@app.get("/api/v1/history")
def history(limit: int = 20) -> dict:
    return {"items": db.recent_scans(limit=min(max(limit, 1), 100))}


@app.post("/api/v1/allowlist")
def add_allowlist(req: AllowlistRequest) -> dict:
    dom = db.add_allowlist(req.domain_or_url, req.note)
    return {"status": "added", "domain": dom}


@app.get("/api/v1/stats")
def stats() -> dict:
    return db.stats()


@app.get("/api/v1/metrics")
def model_metrics() -> dict:
    path = os.path.join(os.path.dirname(__file__), "models", "eval_metrics.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0" />
<meta name="theme-color" content="#090e1a" />
<meta name="mobile-web-app-capable" content="yes" />
<link rel="manifest" href="/manifest.webmanifest" />
<link rel="icon" type="image/png" href="/static/icon-192.png" />
<title>PhishGuard AI — Live Scanner & Threat Dashboard</title>
<style>
  :root {
    --bg: #090e1a; --panel: #121c31; --panel-alt: #18253f; --border: #2a3d5f;
    --text: #f8fafc; --muted: #94a3b8; --cyan: #38bdf8; --emerald: #34d399;
    --gold: #fbbf24; --rose: #fb7185; --indigo: #818cf8;
  }
  * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
  body { margin: 0; background: var(--bg); color: var(--text); padding: 24px; }
  .wrap { max-width: 1120px; margin: 0 auto; }
  header { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 22px; border-bottom: 1px solid var(--border); padding-bottom: 14px; flex-wrap: wrap; }
  h1 { margin: 0; font-size: 22px; color: var(--cyan); }
  .sub { color: var(--muted); font-size: 13px; margin-top: 4px; }
  .grid-kpi { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }
  .card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
  .kpi-val { font-size: 26px; font-weight: 700; margin-bottom: 4px; }
  .kpi-lbl { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }
  .main-grid { display: grid; grid-template-columns: 1.1fr 1fr; gap: 18px; }
  label { display: block; font-size: 12px; color: var(--cyan); font-weight: 600; margin: 10px 0 6px; }
  input, textarea { width: 100%; background: var(--panel-alt); border: 1px solid var(--border); color: var(--text); border-radius: 8px; padding: 11px; font-size: 14px; }
  .row { display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap; }
  button { background: var(--cyan); color: #090e1a; border: none; padding: 10px 15px; border-radius: 8px; font-weight: 700; cursor: pointer; font-size: 13px; }
  button.sec { background: var(--panel-alt); color: var(--text); border: 1px solid var(--border); }
  button.install { background: var(--emerald); color: #090e1a; display: none; }
  .verdict-box { margin-top: 14px; padding: 14px; border-radius: 10px; background: var(--panel-alt); border: 1px solid var(--border); display: none; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; white-space: nowrap; }
  .SAFE { background: #0d2b24; color: var(--emerald); border: 1px solid var(--emerald); }
  .SUSPICIOUS { background: #2d230e; color: var(--gold); border: 1px solid var(--gold); }
  .PHISHING { background: #331422; color: var(--rose); border: 1px solid var(--rose); }
  table { width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 10px; }
  th, td { padding: 8px 6px; text-align: left; border-bottom: 1px solid var(--border); word-break: break-word; }
  th { color: var(--cyan); font-size: 11px; text-transform: uppercase; }
  @media (max-width: 768px) {
    body { padding: 14px; }
    h1 { font-size: 18px; }
    .grid-kpi { grid-template-columns: repeat(2, 1fr); gap: 10px; }
    .main-grid { grid-template-columns: 1fr; }
    .row button { flex: 1 1 46%; }
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>PhishGuard AI — Real-Time Scanner & Threat Dashboard</h1>
      <div class="sub">Seacom Skills University • B.Tech CSE 7th Semester Project (Desktop & Android PWA)</div>
    </div>
    <div style="display:flex;gap:8px;align-items:center">
      <button id="installBtn" class="install" onclick="installPWA()">Install Android App</button>
      <span id="apiStatus" class="badge SAFE">API ONLINE</span>
    </div>
  </header>

  <div class="grid-kpi">
    <div class="card"><div class="kpi-val" id="k-total" style="color:var(--cyan)">0</div><div class="kpi-lbl">Total Scans</div></div>
    <div class="card"><div class="kpi-val" id="k-block" style="color:var(--rose)">0</div><div class="kpi-lbl">Blocked Phishing</div></div>
    <div class="card"><div class="kpi-val" id="k-susp" style="color:var(--gold)">0</div><div class="kpi-lbl">Suspicious Alerts</div></div>
    <div class="card"><div class="kpi-val" id="k-lat" style="color:var(--emerald)">0 ms</div><div class="kpi-lbl">Avg CPU Latency</div></div>
  </div>

  <div class="main-grid">
    <div class="card">
      <h3 style="margin-top:0">Live URL / Email / QR Payload Analyzer</h3>
      <label>Target URL (or decoded QR link)</label>
      <input id="url" value="https://sbi-kyc-verify.top/login" />
      <label>Email / Page Snippet (optional)</label>
      <textarea id="txt" rows="3">URGENT: Your bank KYC is suspended. Verify OTP within 2 hours.</textarea>
      <div class="row">
        <button onclick="scan()">Analyze Threat</button>
        <button class="sec" onclick="document.getElementById('qrInput').click()">Scan QR Image</button>
        <button class="sec" onclick="preset('https://seacomskillsuniversity.org/academics','Official SSU 7th semester syllabus page')">Test Safe URL</button>
        <button class="sec" onclick="preset('https://xn--pypal-4ve.com/signin','Verify password immediately')">Test Homoglyph</button>
        <button class="sec" onclick="allowCurrent()">Allowlist Domain</button>
        <input id="qrInput" type="file" accept="image/*" capture="environment" style="display:none" onchange="scanQRFile(this)" />
      </div>
      <div id="res" class="verdict-box"></div>
    </div>

    <div class="card">
      <h3 style="margin-top:0">Recent Anonymized Audit Log (SHA-256)</h3>
      <table>
        <thead><tr><th>Domain</th><th>Score</th><th>Verdict</th><th>Latency</th></tr></thead>
        <tbody id="hist"></tbody>
      </table>
    </div>
  </div>
</div>

<script>
let deferredPrompt = null;
window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  deferredPrompt = e;
  document.getElementById('installBtn').style.display = 'inline-block';
});
async function installPWA() {
  if (!deferredPrompt) return;
  deferredPrompt.prompt();
  await deferredPrompt.userChoice;
  deferredPrompt = null;
  document.getElementById('installBtn').style.display = 'none';
}
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js').catch(() => {});
}
function localFallback(url, text) {
  const lower = (url || '').toLowerCase();
  let score = 10;
  const reasons = [];
  if (lower.includes('xn--')) { score += 55; reasons.push('Punycode homoglyph detected (offline guard)'); }
  if (/^https?:\/\/\d+\.\d+\.\d+\.\d+/.test(lower)) { score += 50; reasons.push('Raw IP hostname detected (offline guard)'); }
  if (lower.startsWith('http://')) { score += 15; reasons.push('Unencrypted HTTP connection'); }
  if (/\.(top|xyz|click|tk|icu)(\/|$)/.test(lower)) { score += 25; reasons.push('High-risk TLD detected'); }
  if (/urgent|kyc|suspended|otp|blocked/i.test(text || '')) { score += 25; reasons.push('Urgency/KYC cue detected offline'); }
  if (!reasons.length) reasons.push('No offline red flags detected');
  score = Math.min(100, score);
  const verdict = score >= 70 ? 'PHISHING' : score >= 31 ? 'SUSPICIOUS' : 'SAFE';
  return { risk_score: score, verdict, confidence: 0.80, latency_ms: 0.5, cache_hit: false, reasons };
}
function preset(u, t) {
  document.getElementById('url').value = u;
  document.getElementById('txt').value = t;
  scan();
}
function renderResult(d, suffix='') {
  const box = document.getElementById('res');
  box.style.display = 'block';
  box.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center">
      <strong style="font-size:18px">Risk Score: ${d.risk_score} / 100</strong>
      <span class="badge ${d.verdict}">${d.verdict}</span>
    </div>
    <div style="font-size:12px;color:var(--muted);margin:6px 0">Confidence: ${(d.confidence*100).toFixed(1)}% • Latency: ${d.latency_ms} ms • Cache Hit: ${d.cache_hit} ${suffix}</div>
    <ul style="margin:8px 0 0 18px;padding:0;font-size:13px">${d.reasons.map(x => `<li>${x}</li>`).join('')}</ul>
  `;
}
async function scan() {
  const url = document.getElementById('url').value;
  const page_text = document.getElementById('txt').value;
  try {
    const r = await fetch('/api/v1/analyze', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ url, page_text, source: window.innerWidth <= 768 ? 'android_pwa' : 'web_dashboard' })
    });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const d = await r.json();
    document.getElementById('apiStatus').textContent = 'API ONLINE';
    document.getElementById('apiStatus').className = 'badge SAFE';
    renderResult(d);
    refreshStats();
  } catch {
    document.getElementById('apiStatus').textContent = 'OFFLINE GUARD';
    document.getElementById('apiStatus').className = 'badge SUSPICIOUS';
    renderResult(localFallback(url, page_text), '• Offline Fallback');
  }
}
async function scanQRFile(input) {
  const file = input.files && input.files[0];
  if (!file) return;
  if (!('BarcodeDetector' in window)) {
    alert('QR camera/image decoding requires Android Chrome or Edge (BarcodeDetector API). Paste the QR URL manually above.');
    return;
  }
  try {
    const detector = new BarcodeDetector({ formats: ['qr_code'] });
    const bmp = await createImageBitmap(file);
    const codes = await detector.detect(bmp);
    if (!codes.length) { alert('No QR code detected in the image.'); return; }
    document.getElementById('url').value = codes[0].rawValue;
    document.getElementById('txt').value = 'Decoded from QR image/camera scan';
    scan();
  } catch (err) {
    alert('Could not decode QR image: ' + err.message);
  }
}
async function allowCurrent() {
  const domain_or_url = document.getElementById('url').value;
  await fetch('/api/v1/allowlist', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ domain_or_url, note: 'Dashboard allowlist' })
  });
  scan();
}
async function refreshStats() {
  const s = await (await fetch('/api/v1/stats')).json();
  document.getElementById('k-total').textContent = s.total_scans;
  document.getElementById('k-block').textContent = s.blocked_phishing;
  document.getElementById('k-susp').textContent = s.suspicious_warnings;
  document.getElementById('k-lat').textContent = s.avg_latency_ms + ' ms';
  const h = await (await fetch('/api/v1/history?limit=8')).json();
  document.getElementById('hist').innerHTML = h.items.map(i => `
    <tr><td>${i.domain}</td><td>${i.risk_score}</td><td><span class="badge ${i.verdict}">${i.verdict}</span></td><td>${i.latency_ms} ms</td></tr>
  `).join('');
}
// Android Web Share Target auto-handler (?url=...&text=...&title=...)
(() => {
  const p = new URLSearchParams(window.location.search);
  const sharedUrl = p.get('url') || '';
  const sharedText = p.get('text') || p.get('title') || '';
  if (sharedUrl || sharedText) {
    const match = (sharedUrl + ' ' + sharedText).match(/https?:\/\/[^\s]+/i);
    document.getElementById('url').value = sharedUrl || (match ? match[0] : '');
    document.getElementById('txt').value = sharedText;
    if (document.getElementById('url').value) scan();
  }
})();
refreshStats();
</script>
</body>
</html>"""


@app.get("/manifest.webmanifest")
def pwa_manifest() -> JSONResponse:
    manifest = {
        "name": "PhishGuard AI — Mobile Phishing & QR Shield",
        "short_name": "PhishGuard AI",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#090e1a",
        "theme_color": "#090e1a",
        "icons": [
            {"src": "/static/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/static/icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
        "share_target": {
            "action": "/",
            "method": "GET",
            "params": {"title": "title", "text": "text", "url": "url"},
        },
    }
    return JSONResponse(manifest, media_type="application/manifest+json")


@app.get("/sw.js")
def service_worker() -> Response:
    sw_code = (
        "const CACHE = 'phishguard-v1';\n"
        "self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(['/','/manifest.webmanifest']))));\n"
        "self.addEventListener('fetch', e => {\n"
        "  if (e.request.method !== 'GET') return;\n"
        "  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));\n"
        "});\n"
    )
    return Response(content=sw_code, media_type="application/javascript")


@app.get("/", response_class=HTMLResponse)
def dashboard() -> str:
    return DASHBOARD_HTML
