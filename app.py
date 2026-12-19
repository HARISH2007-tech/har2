import os
import smtplib
from email.mime.text import MIMEText
from flask import Flask, jsonify
from flask_cors import CORS
import threading
import time
import requests

app = Flask(__name__)
CORS(app, origins=["https://your-username.github.io"])

# Simulated server list
servers = [
    {"name": "web-01", "url": "https://example.com", "status": "healthy"},
    {"name": "api-01", "url": "https://example.com", "status": "healthy"},
]

def send_alert(server_name):
    """Send email alert when server fails"""
    msg = MIMEText(f"Server {server_name} is down. Please check immediately.")
    msg["Subject"] = f"[CRITICAL] {server_name} DOWN"
    msg["From"] = os.environ.get("EMAIL_USER")
    msg["To"] = os.environ.get("EMAIL_TO")

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as s:
            s.starttls()
            s.login(os.environ.get("EMAIL_USER"), os.environ.get("EMAIL_PASS"))
            s.send_message(msg)
        print(f"Alert email sent for {server_name}")
    except Exception as e:
        print(f"Email failed: {e}")

def monitor_loop():
    """Periodically check server status"""
    while True:
        for s in servers:
            try:
                r = requests.get(s["url"], timeout=5)
                s["status"] = "healthy" if r.status_code == 200 else "down"
            except:
                s["status"] = "down"
                send_alert(s["name"])
        time.sleep(60)  # Check every 60 seconds

@app.route("/api/servers")
def get_servers():
    return jsonify(servers)

@app.route("/")
def home():
    return jsonify({"status": "CloudSentinel backend running"})

if __name__ == "__main__":
    # Start monitoring thread
    threading.Thread(target=monitor_loop, daemon=True).start()
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port)
