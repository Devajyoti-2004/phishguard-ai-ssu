"""Train, benchmark, and export PhishGuard AI models (XGBoost URL + Calibrated NLP)."""

from __future__ import annotations

import json
import os
import random
import time
from typing import Dict, List, Tuple

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from features import extract_url_features, heuristic_penalty

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODELS_DIR, exist_ok=True)


def _build_corpus(seed: int = 42) -> Tuple[List[str], List[str], List[bool], List[bool], List[int]]:
    rng = random.Random(seed)
    urls: List[str] = []
    texts: List[str] = []
    pw_http_flags: List[bool] = []
    ext_form_flags: List[bool] = []
    labels: List[int] = []

    benign_domains = [
        "seacomskillsuniversity.org", "github.com", "google.com", "wikipedia.org",
        "sbi.co.in", "npci.org.in", "nptel.ac.in", "ugc.ac.in", "aicte-india.org",
        "microsoft.com", "python.org", "stackoverflow.com", "coursera.org",
        "linkedin.com", "amazon.in", "irctc.co.in", "digilocker.gov.in", "cbse.gov.in",
    ]
    benign_paths = [
        "/", "/about", "/admissions", "/academics/cse", "/docs/api",
        "/courses/ml-2026", "/portal/dashboard", "/library/resources",
        "/notices/exam-schedule", "/login", "/account/settings", "/help/faq",
    ]
    benign_texts = [
        "Welcome to the university academic portal and semester timetable.",
        "Read the FastAPI documentation and Python package release notes.",
        "Check your official course syllabus, lecture slides, and lab manual.",
        "Sign in to your verified developer repository workspace.",
        "Download your semester admit card from the official university portal.",
        "Manage your regular account preferences and notification settings.",
        "Explore open-source machine learning tutorials and datasets.",
        "Official notice regarding 7th semester project seminar schedule.",
        "",
    ]

    phish_brands = ["sbi", "hdfc", "paytm", "upi", "paypal", "google", "microsoft", "ssu", "amazon", "axis"]
    phish_actions = ["kyc", "verify", "secure", "login", "update", "reward", "bonus", "placement", "refund", "otp"]
    risky_tlds = ["top", "xyz", "click", "tk", "icu", "work", "support", "shop"]
    phish_texts = [
        "URGENT: Your bank KYC will be blocked in 2 hours. Verify immediately.",
        "Congratulations! Pay Rs. 500 registration fee today to confirm internship placement.",
        "Account suspended due to suspicious login! Update password and OTP now.",
        "Claim your instant UPI cashback reward before midnight today.",
        "Final warning: Confirm your student scholarship bank details within 30 minutes.",
        "Security alert: Unusual activity detected. Reset credentials via this link.",
        "Limited time offer: Verify ATM PIN and PAN card to avoid account freeze.",
        "Mandatory semester fee due today! Click here to complete UPI payment.",
        "",
    ]

    # 900 benign samples (including tricky benign paths, shorteners, and modern TLDs)
    for i in range(900):
        dom = rng.choice(benign_domains)
        path = rng.choice(benign_paths)
        sub = rng.choice(["", "", "", "www.", "portal.", "docs.", "student.", "auth.sso."])
        scheme = "http" if (i % 16 == 0) else "https"
        q = f"?ref=nav&token={rng.randint(10, 999)}&next=home" if (i % 4 == 0) else ""
        if i % 15 == 0:
            # Benign shortener link (docs/academic sharing)
            short = rng.choice(["bit.ly", "tinyurl.com"])
            code = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=7))
            url = f"https://{short}/{code}"
        elif i % 14 == 0:
            # Benign startup/dev site on .xyz/.top/.shop
            url = f"https://dev-{rng.choice(['notes','tools','club','lab'])}{rng.randint(1,50)}.{rng.choice(['xyz','top','shop'])}{path}"
        else:
            url = f"{scheme}://{sub}{dom}{path}{q}"
        txt = rng.choice(benign_texts)
        urls.append(url)
        texts.append(txt)
        pw_http_flags.append(False)
        ext_form_flags.append(False)
        labels.append(0)

    # 900 diverse phishing samples across 6 attack families (including stealth .com/.org lures)
    for i in range(900):
        kind = i % 6
        brand = rng.choice(phish_brands)
        act = rng.choice(phish_actions)
        tld = rng.choice(risky_tlds)
        txt = rng.choice(phish_texts)
        pw_http = False
        ext_form = False

        if kind == 0:
            sep = rng.choice(["-", ""])
            url = f"https://{brand}{sep}{act}{rng.randint(1,99)}.{tld}/{act}/signin?token={rng.randint(1000,9999)}"
            ext_form = (i % 2 == 0)
        elif kind == 1:
            url = f"http://{brand}.secure-{act}.verify-user.{tld}/account/{act}"
            pw_http = True
        elif kind == 2:
            url = f"https://xn--{brand}a-{rng.randint(10,99)}e.com/{act}/login"
        elif kind == 3:
            if i % 2 == 0:
                ip = f"{rng.randint(45,198)}.{rng.randint(12,240)}.{rng.randint(1,250)}.{rng.randint(2,250)}"
                url = f"http://{ip}:{rng.choice([80, 8080, 8443])}/{brand}/{act}.php"
                pw_http = True
            else:
                url = f"https://{brand}.com@{act}-portal.{tld}/verify?id={rng.randint(100,999)}"
        elif kind == 4:
            short = rng.choice(["bit.ly", "tinyurl.com", "cutt.ly", "rb.gy"])
            code = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=7))
            url = f"https://{short}/{code}"
            txt = rng.choice(phish_texts[:-1])
            ext_form = (i % 3 == 0)
        else:
            # Stealth phishing hosted on clean-looking .com/.org domain — requires NLP text signal
            clean_lure = rng.choice(["docs-share", "cloud-forms", "portal-notices", "hr-career", "student-help"])
            url = f"https://{clean_lure}-{rng.randint(10,99)}.{rng.choice(['com','org'])}/view/{act}"
            txt = rng.choice(phish_texts[:-1])

        urls.append(url)
        texts.append(txt)
        pw_http_flags.append(pw_http)
        ext_form_flags.append(ext_form)
        labels.append(1)

    return urls, texts, pw_http_flags, ext_form_flags, labels


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred) * 100), 2),
        "precision": round(float(precision_score(y_true, y_pred) * 100), 2),
        "recall": round(float(recall_score(y_true, y_pred) * 100), 2),
        "f1": round(float(f1_score(y_true, y_pred) * 100), 2),
    }


def train_and_benchmark() -> Dict[str, object]:
    urls, texts, pw_flags, ext_flags, labels = _build_corpus()

    X_url_list = []
    heur_list = []
    for u, pw, ef in zip(urls, pw_flags, ext_flags):
        vec, fmap, _ = extract_url_features(u, has_password_form=pw, external_form_action=ef)
        X_url_list.append(vec)
        heur_list.append(heuristic_penalty(fmap))

    X_url = np.array(X_url_list, dtype=np.float32)
    heur = np.array(heur_list, dtype=np.float32)
    y = np.array(labels, dtype=np.int32)
    idx = np.arange(len(y))

    idx_tr, idx_te = train_test_split(idx, test_size=0.20, random_state=42, stratify=y)

    # 1. Baseline: Logistic Regression (URL)
    lr_pipe = Pipeline([("scaler", StandardScaler()), ("lr", LogisticRegression(max_iter=1000, random_state=42))])
    lr_pipe.fit(X_url[idx_tr], y[idx_tr])
    lr_metrics = _metrics(y[idx_te], lr_pipe.predict(X_url[idx_te]))

    # 2. Baseline: Random Forest (URL)
    rf = RandomForestClassifier(n_estimators=120, max_depth=12, random_state=42)
    rf.fit(X_url[idx_tr], y[idx_tr])
    rf_metrics = _metrics(y[idx_te], rf.predict(X_url[idx_te]))

    # 3. NLP Engine: TF-IDF + Calibrated Logistic Regression
    text_pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=3000, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    tr_texts = [texts[i] for i in idx_tr]
    te_texts = [texts[i] for i in idx_te]
    text_pipe.fit(tr_texts, y[idx_tr])
    nlp_metrics = _metrics(y[idx_te], text_pipe.predict(te_texts))

    # 4. Primary URL Engine: XGBoost
    xgb = XGBClassifier(
        n_estimators=150,
        max_depth=5,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        eval_metric="logloss",
        random_state=42,
    )
    xgb.fit(X_url[idx_tr], y[idx_tr])

    # Hybrid Fusion on Held-Out Test Split
    p_url_te = xgb.predict_proba(X_url[idx_te])[:, 1]
    p_txt_te = text_pipe.predict_proba(te_texts)[:, 1]
    s_heur_te = heur[idx_te]

    # When page text is empty, rely more on URL + heuristics; otherwise full 0.60/0.30/0.10 fusion
    fused_scores = []
    for i_local, orig_i in enumerate(idx_te):
        if not texts[orig_i].strip():
            r = 0.80 * p_url_te[i_local] + 0.20 * s_heur_te[i_local]
        else:
            r = 0.60 * p_url_te[i_local] + 0.30 * p_txt_te[i_local] + 0.10 * s_heur_te[i_local]
        fused_scores.append(r)
    fused_arr = np.array(fused_scores)
    hyb_pred = (fused_arr >= 0.50).astype(np.int32)
    hyb_metrics = _metrics(y[idx_te], hyb_pred)

    # Measure real CPU inference latency over test samples
    lat_extract = []
    lat_xgb = []
    lat_nlp = []
    lat_total = []
    for orig_i in idx_te[:120]:
        t0 = time.perf_counter()
        vec, fmap, _ = extract_url_features(urls[orig_i], pw_flags[orig_i], ext_flags[orig_i])
        t1 = time.perf_counter()
        pu = float(xgb.predict_proba(np.array([vec], dtype=np.float32))[0, 1])
        t2 = time.perf_counter()
        pt = float(text_pipe.predict_proba([texts[orig_i]])[0, 1]) if texts[orig_i].strip() else 0.0
        t3 = time.perf_counter()
        _ = 0.60 * pu + 0.30 * pt + 0.10 * heuristic_penalty(fmap)
        t4 = time.perf_counter()

        lat_extract.append((t1 - t0) * 1000)
        lat_xgb.append((t2 - t1) * 1000)
        lat_nlp.append((t3 - t2) * 1000)
        lat_total.append((t4 - t0) * 1000)

    latency = {
        "extract_p50_ms": round(float(np.percentile(lat_extract, 50)), 2),
        "xgb_p50_ms": round(float(np.percentile(lat_xgb, 50)), 2),
        "nlp_p50_ms": round(float(np.percentile(lat_nlp, 50)), 2),
        "total_p50_ms": round(float(np.percentile(lat_total, 50)), 2),
        "total_p95_ms": round(float(np.percentile(lat_total, 95)), 2),
    }

    joblib.dump(xgb, os.path.join(MODELS_DIR, "url_xgb.joblib"))
    joblib.dump(text_pipe, os.path.join(MODELS_DIR, "text_clf.joblib"))

    report = {
        "dataset_size": len(y),
        "train_size": int(len(idx_tr)),
        "test_size": int(len(idx_te)),
        "models": {
            "Logistic Regression": lr_metrics,
            "Random Forest": rf_metrics,
            "NLP Text-Only": nlp_metrics,
            "PhishGuard Hybrid": hyb_metrics,
        },
        "latency_cpu": latency,
    }
    with open(os.path.join(MODELS_DIR, "eval_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return report


if __name__ == "__main__":
    res = train_and_benchmark()
    print(json.dumps(res, indent=2))
