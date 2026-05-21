from flask import Flask, request, jsonify
from datetime import datetime
import requests
import socket
import platform
import json
import os

app = Flask(__name__)

LOG_FILE = "click_logs.json"

# ==========================================
# GEO LOOKUP
# ==========================================

def get_geo(ip):

    try:

        response = requests.get(
            f"http://ip-api.com/json/{ip}",
            timeout=3
        )

        data = response.json()

        return {
            "country": data.get("country", "Unknown"),
            "city": data.get("city", "Unknown"),
            "isp": data.get("isp", "Unknown"),
            "lat": data.get("lat"),
            "lon": data.get("lon")
        }

    except:

        return {
            "country": "Unknown",
            "city": "Unknown",
            "isp": "Unknown",
            "lat": None,
            "lon": None
        }

# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():

    return """
    <h1>NetSpecter Tracking Server</h1>

    <ul>
        <li>/track</li>
        <li>/logs</li>
        <li>/system</li>
    </ul>
    """

# ==========================================
# TRACK
# ==========================================

@app.route("/track")
def track():

    ip = request.headers.get(
        "X-Forwarded-For",
        request.remote_addr
    )

    user_agent = request.headers.get(
        "User-Agent"
    )

    referrer = request.referrer

    accept_language = request.headers.get(
        "Accept-Language"
    )

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    geo = get_geo(ip)

    data = {

        "time": timestamp,
        "ip": ip,
        "country": geo["country"],
        "city": geo["city"],
        "isp": geo["isp"],
        "lat": geo["lat"],
        "lon": geo["lon"],
        "user_agent": user_agent,
        "referrer": referrer,
        "language": accept_language
    }

    print(json.dumps(data, indent=4))

    # SAVE JSON
    if not os.path.exists(LOG_FILE):

        with open(LOG_FILE, "w") as f:
            json.dump([], f)

    with open(LOG_FILE, "r") as f:
        logs = json.load(f)

    logs.append(data)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)

    return f"""
    <h1>Tracking OK</h1>

    <p>IP: {ip}</p>
    <p>Country: {geo['country']}</p>
    <p>City: {geo['city']}</p>
    <p>ISP: {geo['isp']}</p>
    """

# ==========================================
# SHOW LOGS
# ==========================================

@app.route("/logs")
def logs():

    if not os.path.exists(LOG_FILE):

        return jsonify([])

    with open(LOG_FILE, "r") as f:

        data = json.load(f)

    return jsonify(data)

# ==========================================
# SYSTEM INFO
# ==========================================

@app.route("/system")
def system():

    return jsonify({

        "hostname": socket.gethostname(),
        "platform": platform.system(),
        "python_version": platform.python_version()
    })
@app.route("/favicon.ico")
def favicon():
    return "", 204
# ==========================================
# START
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )