import json
import os
import tempfile
import zipfile
from datetime import datetime


def export_json(topo):
    path = os.path.join(tempfile.gettempdir(), f'topology_{int(datetime.now().timestamp())}.json')
    with open(path, 'w') as f:
        json.dump(topo, f, indent=2)
    return path


def export_packettracer_package(topo):
    # create a zip with JSON + instructions + CSVs
    tmpdir = tempfile.mkdtemp()
    json_path = os.path.join(tmpdir, 'topology.json')
    with open(json_path, 'w') as f:
        json.dump(topo, f, indent=2)
    instr_path = os.path.join(tmpdir, 'packet_tracer_instructions.txt')
    with open(instr_path, 'w') as f:
        f.write(_generate_instructions(topo))
    csv_path = os.path.join(tmpdir, 'nodes.csv')
    with open(csv_path, 'w') as f:
        f.write('id,name,ip,desc\n')
        for n in topo['nodes']:
            f.write(f"{n.get('id')},{n.get('name')},{n.get('ip')},{n.get('desc')}\n")
    # make zip
    zip_path = os.path.join(tempfile.gettempdir(), f'packettracer_package_{int(datetime.now().timestamp())}.zip')
    with zipfile.ZipFile(zip_path, 'w') as z:
        z.write(json_path, arcname='topology.json')
        z.write(instr_path, arcname='packet_tracer_instructions.txt')
        z.write(csv_path, arcname='nodes.csv')
    return zip_path


def _generate_instructions(topo):
    lines = []
    lines.append('Packet Tracer Import Instructions')
    lines.append('---------------------------------')
    lines.append('Packet Tracer .pkt is proprietary. This package contains topology.json and CSV to make recreation easy.')
    lines.append('Steps:')
    lines.append('1. Open Packet Tracer.')
    lines.append('2. For each node in nodes.csv create a device: choose appropriate router/switch/pc and set the hostname/ip.')
    lines.append('3. Connect devices using the interface map below (find interfaces in topology.json).')
    lines.append('4. For routers: configure interfaces using the IP addresses you assign per device.')
    lines.append('5. Save your .pkt file from Packet Tracer.')
    lines.append('\n')
    lines.append('Nodes summary:')
    for n in topo['nodes']:
        lines.append(f"- {n.get('id')} | {n.get('name')} | {n.get('ip')} | {n.get('desc')}")
    lines.append('\nLinks:')
    for l in topo['links']:
        lines.append(f"- {l.get('source')} <--> {l.get('target')}  ({l.get('type')})")
    return '\n'.join(lines)
