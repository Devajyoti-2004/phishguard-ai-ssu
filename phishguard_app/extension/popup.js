const API_BASE = "http://127.0.0.1:8000";

function localLexicalFallback(url) {
  const lower = (url || "").toLowerCase();
  let score = 10;
  const reasons = [];
  if (lower.includes("xn--")) { score += 55; reasons.push("Punycode homoglyph detected (offline guard)"); }
  if (/^https?:\/\/\d+\.\d+\.\d+\.\d+/.test(lower)) { score += 50; reasons.push("Raw IP hostname detected (offline guard)"); }
  if (lower.startsWith("http://")) { score += 15; reasons.push("Unencrypted HTTP connection"); }
  if (/\.(top|xyz|click|tk|icu)(\/|$)/.test(lower)) { score += 25; reasons.push("High-risk TLD detected"); }
  if (!reasons.length) reasons.push("No offline lexical red flags found");
  score = Math.min(100, score);
  const verdict = score >= 70 ? "PHISHING" : score >= 31 ? "SUSPICIOUS" : "SAFE";
  return { risk_score: score, verdict, reasons };
}

function render(data, targetUrl, modeText) {
  document.getElementById("mode").textContent = modeText;
  document.getElementById("score").textContent = `${data.risk_score} / 100`;
  const badge = document.getElementById("verdict");
  badge.textContent = data.verdict;
  badge.className = `badge ${data.verdict}`;
  document.getElementById("target").textContent = targetUrl;
  document.getElementById("reasons").innerHTML = data.reasons.map(r => `<li>${r}</li>`).join("");
}

async function scanActiveTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const targetUrl = tab?.url || "https://example.com";
  try {
    const resp = await fetch(`${API_BASE}/api/v1/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: targetUrl, source: "chrome_extension" }),
    });
    if (!resp.ok) throw new Error("API error");
    const data = await resp.json();
    render(data, targetUrl, `API ${data.latency_ms}ms`);
  } catch {
    const fb = localLexicalFallback(targetUrl);
    render(fb, targetUrl, "OFFLINE GUARD");
  }
}

document.getElementById("rescan").addEventListener("click", scanActiveTab);
document.getElementById("allow").addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.url) return;
  try {
    await fetch(`${API_BASE}/api/v1/allowlist`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ domain_or_url: tab.url, note: "Extension allowlist" }),
    });
    scanActiveTab();
  } catch {}
});

scanActiveTab();
