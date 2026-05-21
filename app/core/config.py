# -*- coding: utf-8 -*-

SUSPICIOUS_PORTS = [23, 2323, 4444, 1337, 3389]

SERVICES = {
    20: "FTP DATA",
    21: "FTP",
    22: "SSH",
    23: "TELNET",
    25: "SMTP",
    53: "DNS",
    67: "DHCP",
    68: "DHCP",
    80: "HTTP",
    110: "POP3",
    123: "NTP",
    143: "IMAP",
    161: "SNMP",
    389: "LDAP",
    443: "HTTPS",
    445: "SMB",
    5353: "mDNS",
    3389: "RDP",
}

LOG_FILE = "logs/traffic.log"
GEO_JSON_FILE = "data/geo_hits.json"
MAP_FILE = "data/geo_map.html"
