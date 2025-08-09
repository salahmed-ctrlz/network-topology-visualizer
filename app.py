from flask import Flask, jsonify, request, send_file, render_template
from discovery import discover_from_targets
from exporter import export_json, export_packettracer_package
import json
import os

app = Flask(__name__)
# store topology in memory for demo
TOPOLOGY = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/discover', methods=['POST'])
def api_discover():
    global TOPOLOGY
    data = request.get_json() or {}
    targets = data.get('targets', [])
    snmp_community = data.get('snmp_community', 'public')
    max_hosts = data.get('max_hosts', 128)
    topo = discover_from_targets(targets, snmp_community=snmp_community, max_hosts=max_hosts)
    TOPOLOGY = topo
    return jsonify({'status':'ok', 'nodes': len(topo['nodes']), 'links': len(topo['links'])})

@app.route('/api/topology', methods=['GET'])
def api_topology():
    global TOPOLOGY
    if TOPOLOGY is None:
        # return sample
        here = os.path.join(os.path.dirname(__file__), 'sample_data', 'sample_topology.json')
        with open(here) as f:
            TOPOLOGY = json.load(f)
    return jsonify(TOPOLOGY)

@app.route('/api/import', methods=['POST'])
def api_import():
    global TOPOLOGY
    file = request.files.get('file')
    if not file:
        return jsonify({'error':'no file provided'}), 400
    TOPOLOGY = json.load(file)
    return jsonify({'status':'imported', 'nodes': len(TOPOLOGY['nodes'])})

@app.route('/api/export/json')
def api_export_json():
    global TOPOLOGY
    if TOPOLOGY is None:
        return jsonify({'error':'no topology available'}), 400
    path = export_json(TOPOLOGY)
    return send_file(path, as_attachment=True)

@app.route('/api/export/packettracer')
def api_export_packettracer():
    global TOPOLOGY
    if TOPOLOGY is None:
        return jsonify({'error':'no topology available'}), 400
    path = export_packettracer_package(TOPOLOGY)
    return send_file(path, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
