package edu.ssu.phishguard

import android.annotation.SuppressLint
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import java.net.URLEncoder

/**
 * Android wrapper & Share-Intent receiver for PhishGuard AI.
 * Loads the LAN/hosted FastAPI PWA Dashboard and forwards shared WhatsApp/SMS URLs for instant AI scanning.
 */
class MainActivity : AppCompatActivity() {

    // Update this to your PC's LAN IP (shown by run_lan.ps1) or deployed HTTPS server URL
    private val serverBaseUrl = "http://10.0.2.2:8000" // 10.0.2.2 maps to host localhost in Android Emulator
    private lateinit var webView: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        webView = WebView(this)
        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            cacheMode = WebSettings.LOAD_DEFAULT
        }
        webView.webViewClient = WebViewClient()
        setContentView(webView)

        handleIncomingIntent(intent)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        handleIncomingIntent(intent)
    }

    private fun handleIncomingIntent(intent: Intent?) {
        var targetUrl = ""
        var sharedText = ""

        when (intent?.action) {
            Intent.ACTION_SEND -> {
                sharedText = intent.getStringExtra(Intent.EXTRA_TEXT) ?: ""
                val urlMatch = Regex("https?://\\S+", RegexOption.IGNORE_CASE).find(sharedText)
                targetUrl = urlMatch?.value ?: ""
            }
            Intent.ACTION_VIEW -> {
                val data: Uri? = intent.data
                targetUrl = data?.toString() ?: ""
            }
        }

        if (targetUrl.isNotEmpty() || sharedText.isNotEmpty()) {
            val qUrl = URLEncoder.encode(targetUrl, "UTF-8")
            val qTxt = URLEncoder.encode(sharedText, "UTF-8")
            webView.loadUrl("$serverBaseUrl/?url=$qUrl&text=$qTxt")
        } else {
            webView.loadUrl(serverBaseUrl)
        }
    }
}
