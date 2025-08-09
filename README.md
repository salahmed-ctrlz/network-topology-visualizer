# Network Topology Visualizer

A complete tool to:

- Discover devices using SNMP (preferred) or Nmap fallback.
- Build a topology graph from LLDP/CDP or inferred links.
- Serve an interactive web UI to view and explore the network topology (pan, zoom, search, details).
- Export topology as JSON and as a Packet Tracer package (see limitations below).

This repo contains a ready-to-run Flask backend, a Cytoscape.js frontend, Docker setup, and sample data so you can demo without lab devices.

## Quick start (local)

1. Clone repo.

```bash
git clone <repo>
cd network-topology-visualizer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Start app (single-machine demo mode uses sample data):

```bash
export FLASK_APP=app.py
export FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000
```

3. Open `http://localhost:5000` to see the interactive topology.

4. Use the UI to import `sample_data/sample_topology.json` or run discovery against an IP/range.

## Packet Tracer export note

Cisco Packet Tracer `.pkt` is a proprietary binary format. Creating a fully compatible `.pkt` file that imports automatically into Packet Tracer requires reverse-engineering that format and may not reliably work. This project produces a Packet Tracer *friendly package* (zip) containing:

- `topology.json` — full discovered topology.
- `packet_tracer_instructions.txt` — step-by-step instructions to recreate the topology inside Packet Tracer using the JSON as a guide, with device types, IPs, and interface mappings.
- Optionally a CSV of nodes/links for faster copy/paste into Packet Tracer.

## Endpoints

- `GET /` — interactive UI.
- `POST /api/discover` — start discovery. JSON body example:

```json
{ "targets": ["192.168.1.1/24"], "snmp_community": "public", "max_hosts": 128 }
```

- `GET /api/topology` — returns current topology as JSON.
- `POST /api/import` — upload sample JSON to view.
- `GET /api/export/json` — download `topology.json`.
- `GET /api/export/packettracer` — download Packet Tracer package (zip).

## Dependencies

- Python 3.10+
- Flask
- pysnmp
- python-nmap (for Nmap fallback)
- NetworkX
- PyYAML
- requests
- gunicorn (for production)

## Security notes

- Don't run discovery against networks you don't own.
- SNMP v1/v2c is used here for discovery; production use would require SNMPv3

## License

MIT