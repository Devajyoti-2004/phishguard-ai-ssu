"""24-feature URL, structural, lexical, and DOM-cue extractor for PhishGuard AI."""

from __future__ import annotations

import ipaddress
import math
import re
from dataclasses import dataclass
from typing import Dict, List, Tuple
from urllib.parse import urlparse

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "cutt.ly", "rb.gy", "shorturl.at", "tiny.cc",
}

RISKY_TLDS = {
    "top", "xyz", "click", "tk", "ml", "ga", "cf", "gq", "zip",
    "mov", "work", "support", "buzz", "monster", "icu", "shop",
}

BRAND_KEYWORDS = {
    "sbi", "hdfc", "icici", "axis", "paytm", "phonepe", "gpay", "upi",
    "paypal", "google", "microsoft", "apple", "amazon", "netflix",
    "instagram", "facebook", "linkedin", "github", "university", "ssu",
}

SUSPICIOUS_PATH_TOKENS = {
    "login", "signin", "verify", "kyc", "update", "secure", "account",
    "confirm", "banking", "wallet", "bonus", "reward", "otp", "password",
    "placement", "scholarship", "fee", "refund",
}

FEATURE_NAMES: List[str] = [
    "url_length",
    "host_length",
    "path_length",
    "dot_count",
    "hyphen_count",
    "at_count",
    "question_count",
    "equal_count",
    "slash_count",
    "digit_ratio",
    "shannon_entropy",
    "is_ip_host",
    "has_punycode",
    "has_non_ascii",
    "subdomain_depth",
    "is_risky_tld",
    "brand_in_subdomain",
    "is_shortener",
    "is_https",
    "suspicious_token_count",
    "port_specified",
    "has_double_slash_path",
    "dom_has_password_http",
    "dom_external_form_action",
]


def shannon_entropy(text: str) -> float:
    if not text:
        return 0.0
    freq: Dict[str, int] = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1
    n = len(text)
    return -sum((c / n) * math.log2(c / n) for c in freq.values())


def _is_ip_address(host: str) -> int:
    clean = host.strip("[]")
    try:
        ipaddress.ip_address(clean)
        return 1
    except ValueError:
        return 0


def extract_url_features(
    url: str,
    has_password_form: bool = False,
    external_form_action: bool = False,
) -> Tuple[List[float], Dict[str, float], List[str]]:
    """Extract 24 numerical features plus human-readable risk signals."""
    raw = (url or "").strip()
    if raw and "://" not in raw:
        raw = "http://" + raw

    parsed = urlparse(raw)
    scheme = (parsed.scheme or "http").lower()
    netloc = (parsed.netloc or "").lower()
    host = netloc.split("@")[-1].split(":")[0]
    path = parsed.path or ""
    query = parsed.query or ""
    full_lower = raw.lower()

    url_len = float(len(raw))
    host_len = float(len(host))
    path_len = float(len(path))
    dot_cnt = float(host.count("."))
    hyphen_cnt = float(raw.count("-"))
    at_cnt = float(raw.count("@"))
    q_cnt = float(raw.count("?"))
    eq_cnt = float(raw.count("="))
    slash_cnt = float(path.count("/"))

    digits = sum(1 for c in host if c.isdigit())
    digit_ratio = float(digits / max(len(host), 1))
    entropy = float(shannon_entropy(host + path))

    is_ip = float(_is_ip_address(host))
    has_puny = float(1 if "xn--" in host else 0)
    has_non_ascii = float(1 if any(ord(c) > 127 for c in raw) else 0)

    parts = [p for p in host.split(".") if p]
    sub_depth = float(max(0, len(parts) - 2)) if not is_ip else 0.0
    tld = parts[-1] if parts else ""
    is_risky_tld = float(1 if tld in RISKY_TLDS else 0)

    reg_domain = ".".join(parts[-2:]) if len(parts) >= 2 else host
    sub_text = ".".join(parts[:-2]) if len(parts) > 2 else ""
    brand_in_sub = float(1 if any(b in sub_text for b in BRAND_KEYWORDS) else 0)
    # Also flag brand + suspicious modifier in a risky/unusual domain (e.g. sbi-kyc-verify.top)
    brand_with_risky = float(
        1
        if (any(b in reg_domain for b in BRAND_KEYWORDS) and (is_risky_tld or hyphen_cnt >= 2))
        else 0
    )
    brand_spoof_flag = max(brand_in_sub, brand_with_risky)

    is_shortener = float(1 if reg_domain in SHORTENER_DOMAINS else 0)
    is_https = float(1 if scheme == "https" else 0)

    tokens = set(re.split(r"[^a-z0-9]+", full_lower))
    susp_tokens = float(sum(1 for t in SUSPICIOUS_PATH_TOKENS if t in tokens))

    port_specified = float(1 if ":" in netloc.split("@")[-1] else 0)
    double_slash_path = float(1 if "//" in path else 0)
    dom_pw_http = float(1 if (has_password_form and not is_https) else 0)
    dom_ext_form = float(1 if external_form_action else 0)

    vec = [
        url_len,
        host_len,
        path_len,
        dot_cnt,
        hyphen_cnt,
        at_cnt,
        q_cnt,
        eq_cnt,
        slash_cnt,
        digit_ratio,
        entropy,
        is_ip,
        has_puny,
        has_non_ascii,
        sub_depth,
        is_risky_tld,
        brand_spoof_flag,
        is_shortener,
        is_https,
        susp_tokens,
        port_specified,
        double_slash_path,
        dom_pw_http,
        dom_ext_form,
    ]
    feat_map = dict(zip(FEATURE_NAMES, vec))

    reasons: List[str] = []
    if has_puny or has_non_ascii:
        reasons.append("Punycode / Unicode homoglyph spoofing detected")
    if is_ip:
        reasons.append("Raw IP address used instead of verified domain")
    if brand_spoof_flag:
        reasons.append(f"Brand keyword combined with suspicious host/TLD (.{tld or 'host'})")
    elif is_risky_tld:
        reasons.append(f"High-risk top-level domain (.{tld})")
    if is_shortener:
        reasons.append("URL shortener hides final destination")
    if at_cnt > 0:
        reasons.append("URL contains '@' redirect obfuscation")
    if dom_pw_http:
        reasons.append("Password form served over unencrypted HTTP")
    if dom_ext_form:
        reasons.append("Login form submits credentials to external host")
    if not is_https and not dom_pw_http:
        reasons.append("Insecure HTTP connection (no TLS)")
    if sub_depth >= 2:
        reasons.append(f"Deep subdomain nesting ({int(sub_depth)} levels)")
    if susp_tokens >= 2:
        reasons.append("Multiple credential/urgency keywords in URL path")
    if entropy >= 3.8:
        reasons.append("High character entropy typical of generated URLs")

    return vec, feat_map, reasons


def heuristic_penalty(feat_map: Dict[str, float]) -> float:
    """Compute a normalized [0, 1] deterministic safety guardrail score."""
    score = 0.0
    if feat_map["has_punycode"] or feat_map["has_non_ascii"]:
        score += 0.45
    if feat_map["is_ip_host"]:
        score += 0.40
    if feat_map["brand_in_subdomain"]:
        score += 0.30
    if feat_map["is_risky_tld"]:
        score += 0.20
    if feat_map["is_shortener"]:
        score += 0.20
    if feat_map["at_count"] > 0:
        score += 0.25
    if feat_map["dom_has_password_http"] or feat_map["dom_external_form_action"]:
        score += 0.30
    if not feat_map["is_https"]:
        score += 0.10
    if feat_map["suspicious_token_count"] >= 2:
        score += 0.15
    return min(1.0, score)
