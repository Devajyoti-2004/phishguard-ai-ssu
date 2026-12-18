package edu.ssu.phishguard

import java.net.URI

data class ScanVerdict(
    val riskScore: Int,
    val verdict: String,
    val reasons: List<String>
)

/**
 * Pure-Kotlin offline lexical & spoofing guardrail so Android works even without backend connectivity.
 */
object LocalPhishGuard {
    private val riskyTlds = setOf("top", "xyz", "click", "tk", "ml", "ga", "cf", "gq", "icu", "shop")
    private val shorteners = setOf("bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy")
    private val urgencyKeywords = listOf("urgent", "kyc", "suspended", "blocked", "otp", "pin", "fee", "claim")

    fun analyzeOffline(rawUrl: String, snippet: String = ""): ScanVerdict {
        val url = if (rawUrl.contains("://")) rawUrl.trim() else "http://${rawUrl.trim()}"
        val lower = url.lowercase()
        var score = 8
        val reasons = mutableListOf<String>()

        val host = try {
            URI(url).host?.lowercase() ?: ""
        } catch (_: Exception) {
            ""
        }

        if (host.contains("xn--") || url.any { it.code > 127 }) {
            score += 55
            reasons.add("Punycode / Unicode homoglyph spoofing detected")
        }
        if (Regex("^\\d+\\.\\d+\\.\\d+\\.\\d+$").matches(host)) {
            score += 50
            reasons.add("Raw IP hostname used instead of verified domain")
        }
        val tld = host.substringAfterLast(".", "")
        if (tld in riskyTlds) {
            score += 25
            reasons.add("High-risk top-level domain (.$tld)")
        }
        if (shorteners.any { host == it || host.endsWith(".$it") }) {
            score += 20
            reasons.add("URL shortener hides final destination")
        }
        if (lower.startsWith("http://")) {
            score += 12
            reasons.add("Insecure HTTP connection (no TLS)")
        }
        if (urgencyKeywords.any { snippet.lowercase().contains(it) }) {
            score += 25
            reasons.add("High-urgency social engineering wording detected")
        }

        if (reasons.isEmpty()) {
            reasons.add("Clean domain structure with HTTPS & no offline red flags")
        }
        val finalScore = score.coerceIn(0, 100)
        val verdict = when {
            finalScore >= 70 -> "PHISHING"
            finalScore >= 31 -> "SUSPICIOUS"
            else -> "SAFE"
        }
        return ScanVerdict(finalScore, verdict, reasons.take(3))
    }
}
