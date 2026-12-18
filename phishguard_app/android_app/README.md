# PhishGuard AI — Android Usage Guide

## Option A: Instant Android App (PWA — Zero Android Studio Required)
1. On your Windows PC, run:
   ```powershell
   cd C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\phishguard_app
   .\run_lan.ps1
   ```
2. Connect your Android phone to the **same Wi-Fi** (or USB tether) and open the printed **Android URL** (e.g., `http://192.168.x.x:8000`) in **Chrome on Android**.
3. Tap **Install Android App** (or Chrome `⋮` → **Install app / Add to Home screen**).
4. **Share from WhatsApp / SMS / Gmail:** Tap **Share → PhishGuard AI** on any suspicious message/link to auto-scan it!
5. **Scan QR Codes:** Tap **Scan QR Image** to inspect QR images or camera captures via Android Chrome's `BarcodeDetector`.

## Option B: Native Android Kotlin App (`android_app/`)
1. Open `phishguard_app/android_app` in **Android Studio**.
2. Set `serverBaseUrl` in `MainActivity.kt` (`10.0.2.2:8000` for Emulator, or your PC's Wi-Fi IP for a physical phone).
3. Build & Run (`Shift+F10`). Includes `ACTION_SEND` / `ACTION_VIEW` intent filters + `LocalPhishGuard.kt` offline scanner.
