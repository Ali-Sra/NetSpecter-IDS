# -*- coding: utf-8 -*-

import json
from pathlib import Path
from colorama import Fore, Style

from app.core.config import LOG_FILE, GEO_JSON_FILE


def color_print(text, color=Fore.WHITE):
    print(color + text + Style.RESET_ALL)


def save_log(text):
    Path(LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(text + "\n")


def is_private_ip(ip):
    return (
        ip.startswith("192.168.") or
        ip.startswith("10.") or
        ip.startswith("172.") or
        ip.startswith("127.")
    )


def save_geo_hit(ip, country, isp, lat=None, lon=None):
    Path(GEO_JSON_FILE).parent.mkdir(parents=True, exist_ok=True)

    hits = []
    path = Path(GEO_JSON_FILE)

    if path.exists():
        try:
            hits = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            hits = []

    hits.append({
        "ip": ip,
        "country": country,
        "isp": isp,
        "lat": lat,
        "lon": lon,
    })

    path.write_text(json.dumps(hits, ensure_ascii=False, indent=2), encoding="utf-8")
