# NetSpecter IDS - Separate Project

Ein separates Python-Projekt für Packet Sniffing, einfache IDS-Erkennung, Service-Erkennung, MAC-Vendor-Anzeige, Geo-IP und eine HTML-Geo-Map.

## Struktur

```text
netspecter_ids_project/
├── run.py
├── requirements.txt
├── app/
│   └── core/
│       ├── config.py
│       ├── helpers.py
│       ├── lookup.py
│       ├── map_generator.py
│       └── packet_sniffer.py
├── data/
│   ├── geo_hits.json
│   └── geo_map.html
├── logs/
│   └── traffic.log
└── docs/
```

## Installation

```powershell
cd netspecter_ids_project
py -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Start

```powershell
py run.py
```

Wichtig: Unter Windows muss der Packet Sniffer meistens als Administrator gestartet werden. Außerdem braucht Scapy oft Npcap.

## Geo-Map

Die Map wird automatisch regelmäßig erstellt:

```text
data/geo_map.html
```

Diese Datei kann im Browser geöffnet werden.

## Hinweis

Dieses Projekt ist nur für Lernzwecke und eigene Netzwerke gedacht. Nicht ohne Erlaubnis in fremden Netzwerken benutzen.
