# -*- coding: utf-8 -*-

import json
from pathlib import Path
import folium

from app.core.config import GEO_JSON_FILE, MAP_FILE


def generate_geo_map():
    geo_path = Path(GEO_JSON_FILE)
    map_path = Path(MAP_FILE)
    map_path.parent.mkdir(parents=True, exist_ok=True)

    m = folium.Map(location=[30, 10], zoom_start=2)

    if geo_path.exists():
        try:
            hits = json.loads(geo_path.read_text(encoding="utf-8"))
        except Exception:
            hits = []

        seen = set()
        for hit in hits:
            ip = hit.get("ip")
            lat = hit.get("lat")
            lon = hit.get("lon")

            if not ip or lat is None or lon is None or ip in seen:
                continue

            seen.add(ip)
            popup = f"IP: {ip}<br>Country: {hit.get('country')}<br>ISP: {hit.get('isp')}"
            folium.Marker([lat, lon], popup=popup).add_to(m)

    m.save(str(map_path))
    return map_path


if __name__ == "__main__":
    print(generate_geo_map())
