# -*- coding: utf-8 -*-

import requests

geo_cache = {}
mac_vendor_cache = {}


def geo_lookup(ip):
    if ip in geo_cache:
        return geo_cache[ip]

    try:
        response = requests.get(f"http://ip-api.com/json/{ip}", timeout=2)
        data = response.json()

        country = data.get("country", "Unknown")
        isp = data.get("isp", "Unknown")
        lat = data.get("lat")
        lon = data.get("lon")

        geo_cache[ip] = (country, isp, lat, lon)
        return country, isp, lat, lon

    except Exception:
        geo_cache[ip] = ("Unknown", "Unknown", None, None)
        return "Unknown", "Unknown", None, None


def mac_vendor_lookup(mac):
    oui = mac[:8].upper()

    if oui in mac_vendor_cache:
        return mac_vendor_cache[oui]

    vendors = {
        "B4:69:21": "Intel",
        "E4:75:DC": "Cisco / Router",
        "3C:52:82": "Apple",
        "F4:F5:D8": "Samsung",
    }

    vendor = vendors.get(oui, "Unknown Vendor")
    mac_vendor_cache[oui] = vendor
    return vendor
