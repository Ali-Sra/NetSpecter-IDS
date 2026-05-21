# -*- coding: utf-8 -*-

import threading
import time
from collections import defaultdict
from datetime import datetime

from colorama import Fore, init
from scapy.all import ARP, DNS, Ether, ICMP, IP, TCP, UDP, sniff
from scapy.layers.http import HTTPRequest

from app.core.config import SERVICES, SUSPICIOUS_PORTS
from app.core.helpers import color_print, is_private_ip, save_geo_hit, save_log
from app.core.lookup import geo_lookup, mac_vendor_lookup
from app.core.map_generator import generate_geo_map

traffic_stats = defaultdict(int)
connection_counter = defaultdict(int)
risk_scores = defaultdict(int)

packet_counter = 0
alert_counter = 0
last_reset = time.time()


def banner():
    color_print("=" * 70, Fore.CYAN)
    color_print("        NetSpecter IDS - Advanced Network Monitor", Fore.CYAN)
    color_print("=" * 70, Fore.CYAN)


def increase_risk(ip, value):
    risk_scores[ip] += value
    if risk_scores[ip] >= 50:
        color_print(f"[RISK] {ip} Risk Score = {risk_scores[ip]}", Fore.RED)


def print_top_talkers():
    color_print("\n[TOP TALKERS]", Fore.CYAN)
    top = sorted(traffic_stats.items(), key=lambda x: x[1], reverse=True)[:5]
    for ip, count in top:
        print(f"{ip} -> {count} packets")


def live_stats():
    while True:
        time.sleep(10)
        color_print("\n" + "=" * 70, Fore.GREEN)
        print(f"Total Packets : {packet_counter}")
        print(f"Total Alerts  : {alert_counter}")
        print(f"Known Devices : {len(traffic_stats)}")
        print_top_talkers()
        color_print("=" * 70 + "\n", Fore.GREEN)

        try:
            map_file = generate_geo_map()
            color_print(f"[MAP] Geo map updated: {map_file}", Fore.LIGHTGREEN_EX)
        except Exception:
            pass


def print_layers(packet):
    color_print("[LAYER INFO]", Fore.YELLOW)

    if packet.haslayer(Ether):
        print("Layer 2 -> Ethernet")
    if packet.haslayer(ARP):
        print("Layer 2 -> ARP")
    if packet.haslayer(IP):
        print("Layer 3 -> IP")
    if packet.haslayer(ICMP):
        print("Layer 3 -> ICMP")
    if packet.haslayer(TCP):
        print("Layer 4 -> TCP")
    if packet.haslayer(UDP):
        print("Layer 4 -> UDP")
    if packet.haslayer(DNS):
        print("Layer 7 -> DNS")
    if packet.haslayer(HTTPRequest):
        print("Layer 7 -> HTTP")


def detect(packet):
    global packet_counter, alert_counter, last_reset

    packet_counter += 1

    if time.time() - last_reset > 10:
        connection_counter.clear()
        last_reset = time.time()

    timestamp = datetime.now().strftime("%H:%M:%S")

    if packet.haslayer(ARP):
        src_ip = packet[ARP].psrc
        dst_ip = packet[ARP].pdst
        text = f"[{timestamp}] [ARP] {src_ip} is asking about {dst_ip}"
        color_print(text, Fore.MAGENTA)
        save_log(text)
        print_layers(packet)
        print("-" * 60)
        return

    if not packet.haslayer(IP):
        return

    src = packet[IP].src
    dst = packet[IP].dst
    traffic_stats[src] += 1

    if packet.haslayer(TCP):
        sport = packet[TCP].sport
        dport = packet[TCP].dport
        connection_counter[src] += 1

        text = f"[{timestamp}] [TCP] {src}:{sport} -> {dst}:{dport}"
        color_print(text, Fore.WHITE)
        save_log(text)

        if packet.haslayer(Ether):
            src_mac = packet[Ether].src
            dst_mac = packet[Ether].dst
            vendor = mac_vendor_lookup(src_mac)
            mac_text = f"[MAC] {src_mac} ({vendor}) -> {dst_mac}"
            color_print(mac_text, Fore.BLUE)
            save_log(mac_text)

        if not is_private_ip(src):
            country, isp, lat, lon = geo_lookup(src)
            geo_text = f"[GEO] {src} | {country} | {isp}"
            color_print(geo_text, Fore.CYAN)
            save_log(geo_text)
            save_geo_hit(src, country, isp, lat, lon)

        if dport in SERVICES:
            service_text = f"[SERVICE] {SERVICES[dport]} Traffic"
            color_print(service_text, Fore.GREEN)
            save_log(service_text)

        if dport == 443:
            tls_text = "[TLS] Encrypted HTTPS Traffic"
            color_print(tls_text, Fore.LIGHTBLUE_EX)
            save_log(tls_text)

        if packet.haslayer(HTTPRequest):
            try:
                host = packet[HTTPRequest].Host.decode()
                path = packet[HTTPRequest].Path.decode()
                http_text = f"[HTTP] Host={host} Path={path}"
                color_print(http_text, Fore.YELLOW)
                save_log(http_text)
            except Exception:
                pass

        if packet.haslayer(DNS):
            try:
                query = packet[DNS].qd.qname.decode()
                dns_text = f"[DNS] Query={query}"
                color_print(dns_text, Fore.LIGHTMAGENTA_EX)
                save_log(dns_text)
            except Exception:
                pass

        if dport in SUSPICIOUS_PORTS:
            alert_counter += 1
            increase_risk(src, 10)
            alert_text = f"[ALERT] Suspicious Port Detected: {dport}"
            color_print(alert_text, Fore.RED)
            save_log(alert_text)

        if connection_counter[src] > 50:
            alert_counter += 1
            increase_risk(src, 20)
            scan_text = f"[ALERT] Possible Port Scan from {src}"
            color_print(scan_text, Fore.RED)
            save_log(scan_text)

        if len(packet) > 1500:
            warning = f"[WARNING] Large Packet ({len(packet)} bytes)"
            color_print(warning, Fore.YELLOW)
            save_log(warning)

        print_layers(packet)
        print("-" * 60)


def main():
    init(autoreset=True)
    banner()

    threading.Thread(target=live_stats, daemon=True).start()
    color_print("Starting Packet Capture...", Fore.GREEN)

    sniff(prn=detect, store=False)
