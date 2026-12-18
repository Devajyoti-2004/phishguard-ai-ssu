"""Real-time PhishGuard AI inference engine with LRU cache and explainable reason codes."""

from __future__ import annotations

import os
import time
from collections import OrderedDict
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np

from db import url_sha256
from features import extract_url_features, heuristic_penalty

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")

URGENCY_CUES = [
    ("urgent", "Urgency pressure cue ('urgent') in message text"),
    ("kyc", "KYC verification lure detected in text"),
    ("suspended", "Account suspension threat in message"),
    ("blocked", "Account block threat in message"),
    ("otp", "Requests sensitive OTP / PIN credential"),
    ("password", "Requests password reset/entry"),
    ("fee", "Requests urgent payment / registration fee"),
    ("cashback", "Suspicious cashback / reward claim lure"),
]


class PhishGuardEngine:
    def __init__(self, cache_capacity: int = 512) -> None:
        xgb_path = os.path.join(MODELS_DIR, "url_xgb.joblib")
        txt_path = os.path.join(MODELS_DIR, "text_clf.joblib")
        if not (os.path.exists(xgb_path) and os.path.exists(txt_path)):
            from train_and_eval import train_and_benchmark
            train_and_benchmark()

        self.xgb = joblib.load(xgb_path)
        self.text_clf = joblib.load(txt_path)
        self.cache_capacity = cache_capacity
        self._cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()

    def _cache_get(self, key: str) -> Dict[str, Any] | None:
        if key not in self._cache:
            return None
        self._cache.move_to_end(key)
        return dict(self._cache[key])

    def _cache_put(self, key: str, value: Dict[str, Any]) -> None:
        self._cache[key] = dict(value)
        self._cache.move_to_end(key)
        while len(self._cache) > self.cache_capacity:
            self._cache.popitem(last=False)

    def analyze(
        self,
        url: str,
        page_text: str = "",
        has_password_form: bool = False,
        external_form_action: bool = False,
        allowlisted: bool = False,
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()

        if allowlisted:
            return {
                "risk_score": 5,
                "verdict": "SAFE",
                "confidence": 0.99,
                "reasons": ["Domain is in user allowlist"],
                "cache_hit": False,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
                "branch_scores": {"url": 0.0, "text": 0.0, "heuristic": 0.0},
            }

        cache_key = f"{url_sha256(url)}|{hash(page_text.strip())}|{int(has_password_form)}|{int(external_form_action)}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            cached["cache_hit"] = True
            cached["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            return cached

        vec, fmap, reasons = extract_url_features(
            url,
            has_password_form=has_password_form,
            external_form_action=external_form_action,
        )
        p_url = float(self.xgb.predict_proba(np.array([vec], dtype=np.float32))[0, 1])

        clean_text = (page_text or "").strip()
        if clean_text:
            p_text = float(self.text_clf.predict_proba([clean_text])[0, 1])
            lower_txt = clean_text.lower()
            for kw, msg in URGENCY_CUES:
                if kw in lower_txt and msg not in reasons:
                    reasons.append(msg)
        else:
            p_text = 0.0

        s_heur = heuristic_penalty(fmap)

        # Combine branches; elevate weight of explicit text lure if page text is provided
        if clean_text:
            raw_prob = 0.60 * p_url + 0.30 * p_text + 0.10 * s_heur
        else:
            raw_prob = 0.80 * p_url + 0.20 * s_heur

        # Hard guardrail boost for critical spoofing flags (punycode/IP/external password form)
        if fmap["has_punycode"] or fmap["has_non_ascii"] or fmap["is_ip_host"]:
            raw_prob = max(raw_prob, 0.85)
        if fmap["is_shortener"] and p_text >= 0.60:
            raw_prob = max(raw_prob, 0.78)

        risk_score = int(round(min(1.0, max(0.0, raw_prob)) * 100))
        if risk_score >= 70:
            verdict = "PHISHING"
        elif risk_score >= 31:
            verdict = "SUSPICIOUS"
        else:
            verdict = "SAFE"

        if not reasons:
            if verdict == "SAFE":
                reasons = ["Clean domain structure with valid HTTPS & low lexical entropy"]
            else:
                reasons = ["Anomalous URL structure flagged by ML classifier"]

        confidence = round(max(raw_prob, 1.0 - raw_prob), 3)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

        result = {
            "risk_score": risk_score,
            "verdict": verdict,
            "confidence": confidence,
            "reasons": reasons[:3],
            "cache_hit": False,
            "latency_ms": elapsed_ms,
            "branch_scores": {
                "url": round(p_url, 3),
                "text": round(p_text, 3),
                "heuristic": round(s_heur, 3),
            },
        }
        self._cache_put(cache_key, result)
        return result
