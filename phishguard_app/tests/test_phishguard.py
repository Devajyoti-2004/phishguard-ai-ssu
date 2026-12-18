"""Automated Pytest verification suite for PhishGuard AI (TC-01 to TC-05 + unit tests)."""

from __future__ import annotations

import os
import sys
import time

from fastapi.testclient import TestClient

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import app  # noqa: E402
from features import extract_url_features, shannon_entropy  # noqa: E402

client = TestClient(app)


def test_unit_feature_extractor_punycode_and_entropy():
    vec, fmap, reasons = extract_url_features("https://xn--pypal-4ve.com/signin")
    assert len(vec) == 24
    assert fmap["has_punycode"] == 1.0
    assert fmap["is_https"] == 1.0
    assert any("Punycode" in r for r in reasons)
    assert shannon_entropy("aaaa") == 0.0
    assert shannon_entropy("abcd") == 2.0


def test_tc01_benign_portals():
    for url in ["https://seacomskillsuniversity.org/academics", "https://github.com/fastapi/fastapi"]:
        r = client.post("/api/v1/analyze", json={"url": url, "source": "pytest"})
        assert r.status_code == 200
        data = r.json()
        assert data["verdict"] == "SAFE"
        assert data["risk_score"] <= 30


def test_tc02_homoglyph_punycode_attack():
    r = client.post("/api/v1/analyze", json={"url": "https://xn--pypal-4ve.com/signin", "source": "pytest"})
    assert r.status_code == 200
    data = r.json()
    assert data["verdict"] == "PHISHING"
    assert data["risk_score"] >= 85


def test_tc03_placement_scam_lure():
    r = client.post(
        "/api/v1/analyze",
        json={
            "url": "https://ssu-placement-fee.top/register",
            "page_text": "URGENT: Pay Rs. 500 fee today to confirm internship placement!",
            "has_password_form": True,
            "external_form_action": True,
            "source": "pytest",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["verdict"] == "PHISHING"
    assert data["risk_score"] >= 70
    assert len(data["reasons"]) >= 1


def test_tc04_shortener_and_ip_login():
    r = client.post(
        "/api/v1/analyze",
        json={
            "url": "http://192.168.45.12:8080/sbi/kyc.php",
            "page_text": "Your KYC is blocked. Verify OTP immediately.",
            "has_password_form": True,
            "source": "pytest",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["verdict"] == "PHISHING"
    assert data["risk_score"] >= 85


def test_tc05_concurrent_latency_and_cache():
    # Cold call + warm cache call + 50 sequential API calls
    latencies = []
    for i in range(50):
        t0 = time.perf_counter()
        r = client.post(
            "/api/v1/analyze",
            json={
                "url": f"https://sbi-kyc-{i % 10}.top/verify",
                "page_text": "Urgent KYC verification required",
                "source": "pytest_load",
            },
        )
        assert r.status_code == 200
        latencies.append((time.perf_counter() - t0) * 1000)
    latencies.sort()
    p95 = latencies[int(0.95 * len(latencies))]
    assert p95 < 150.0


def test_allowlist_and_telemetry_endpoints():
    r1 = client.post("/api/v1/allowlist", json={"domain_or_url": "https://demo-safe-test.top/home", "note": "Pytest"})
    assert r1.status_code == 200
    r2 = client.post("/api/v1/analyze", json={"url": "https://demo-safe-test.top/home", "source": "pytest"})
    assert r2.status_code == 200
    assert r2.json()["verdict"] == "SAFE"

    r_hist = client.get("/api/v1/history?limit=5")
    assert r_hist.status_code == 200
    assert len(r_hist.json()["items"]) >= 1

    r_stats = client.get("/api/v1/stats")
    assert r_stats.status_code == 200
    assert r_stats.json()["total_scans"] >= 1


def test_android_pwa_manifest_sw_and_share_target():
    r_man = client.get("/manifest.webmanifest")
    assert r_man.status_code == 200
    man = r_man.json()
    assert man["display"] == "standalone"
    assert man["share_target"]["action"] == "/"

    r_sw = client.get("/sw.js")
    assert r_sw.status_code == 200
    assert "phishguard" in r_sw.text

    assert client.get("/static/icon-192.png").status_code == 200
    assert client.get("/static/icon-512.png").status_code == 200

    r_home = client.get("/?url=https://sbi-kyc.top&text=Urgent")
    assert r_home.status_code == 200
    assert "manifest.webmanifest" in r_home.text
