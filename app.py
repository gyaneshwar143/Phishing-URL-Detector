from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse
import re
import socket
from datetime import datetime

app = Flask(__name__)

SUSPICIOUS_WORDS = {
    "login", "verify", "verification", "account", "secure", "update",
    "password", "signin", "banking", "confirm", "wallet", "payment",
    "free", "bonus", "gift", "urgent", "suspend", "support"
}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "rb.gy"}
TRUSTED_EXAMPLES = {"google.com", "microsoft.com", "apple.com", "wikipedia.org", "github.com"}

def analyze_url(raw_url):
    raw_url = (raw_url or "").strip()
    if not raw_url:
        raise ValueError("Please enter a URL.")

    candidate = raw_url if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", raw_url) else "http://" + raw_url
    parsed = urlparse(candidate)
    host = (parsed.hostname or "").lower().strip(".")
    if not host or "." not in host or " " in host:
        raise ValueError("Please enter a valid website address, such as https://example.com.")

    score, reasons = 0, []
    def flag(points, message):
        nonlocal score
        score += points
        reasons.append(message)

    if parsed.scheme.lower() != "https":
        flag(15, "The URL does not use HTTPS encryption.")
    if re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", host):
        flag(25, "The domain uses a direct IP address instead of a normal domain name.")
    if len(raw_url) > 100:
        flag(10, "The URL is unusually long.")
    if "@" in raw_url:
        flag(20, "The URL contains '@', which can hide the actual destination.")
    if host.count("-") >= 2:
        flag(10, "The domain contains several hyphens.")
    if host.count(".") >= 4:
        flag(10, "The domain has an unusually large number of subdomains.")
    if host in SHORTENERS:
        flag(20, "The URL uses a public link-shortening service.")
    if any(word in (host + parsed.path).lower() for word in SUSPICIOUS_WORDS):
        flag(15, "The URL contains words commonly used in deceptive login or account messages.")
    if re.search(r"%[0-9a-fA-F]{2}", raw_url):
        flag(5, "The URL contains encoded characters that make its destination harder to read.")
    if host.startswith("xn--") or ".xn--" in host:
        flag(20, "The domain uses internationalized/punycode characters.")
    if len(host.split(".")[0]) > 25:
        flag(10, "The main domain label is unusually long.")
    if not reasons:
        reasons.append("No obvious warning signs were found by the basic URL checks.")

    score = min(score, 100)
    if score >= 50:
        verdict, level, color = "Potential phishing", "High", "danger"
        advice = "Do not enter passwords, payment details, or personal information. Verify the domain through an official source."
    elif score >= 25:
        verdict, level, color = "Suspicious URL", "Medium", "warning"
        advice = "Be cautious. Check the exact domain and reach the service through its official app or website."
    else:
        verdict, level, color = "No obvious threat detected", "Low", "safe"
        advice = "The basic checks found few warning signs. This does not prove the website is safe."

    return {
        "url": raw_url, "verdict": verdict, "risk": level, "score": score,
        "color": color, "reasons": reasons, "advice": advice,
        "checked_at": datetime.now().strftime("%d %b %Y, %I:%M %p")
    }

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/scan", methods=["POST"])
def scan():
    data = request.get_json(silent=True) or request.form
    try:
        return jsonify(analyze_url(data.get("url", "")))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port= int(os.environ.get("PORT", 5000)), debug=False)
