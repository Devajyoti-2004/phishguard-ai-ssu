// PhishGuard AI passive credential-form & external-action detector
(() => {
  const forms = Array.from(document.querySelectorAll("form"));
  const hasPassword = forms.some(f => f.querySelector("input[type='password']"));
  if (!hasPassword) return;

  const pageHost = window.location.hostname;
  const externalAction = forms.some(f => {
    try {
      const action = f.getAttribute("action") || "";
      if (!action.startsWith("http")) return false;
      return new URL(action).hostname !== pageHost;
    } catch {
      return false;
    }
  });

  if (externalAction || (window.location.protocol === "http:" && pageHost !== "localhost" && pageHost !== "127.0.0.1")) {
    const banner = document.createElement("div");
    banner.style.cssText =
      "position:fixed;top:0;left:0;right:0;z-index:2147483647;background:#9f1239;color:#fff;" +
      "padding:10px 16px;font:600 13px 'Segoe UI',sans-serif;text-align:center;box-shadow:0 4px 12px rgba(0,0,0,.4)";
    banner.textContent = "PhishGuard AI Warning: This login form uses an insecure connection or submits credentials to an external domain.";
    document.body.prepend(banner);
  }
})();
