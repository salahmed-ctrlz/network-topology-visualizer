import nmap
import json
import ipaddress
from pysnmp.hlapi import *
import networkx as nx
import time

# Basic SNMP helpers (v2c)

def snmp_get(target, oid, community='public', timeout=1, retries=0):
    iterator = getCmd(SnmpEngine(),
                      CommunityData(community, mpModel=0),
                      UdpTransportTarget((target, 161), timeout=timeout, retries=retries),
                      ContextData(),
                      ObjectType(ObjectIdentity(oid)))
    errorIndication, errorStatus, errorIndex, varBinds = next(iterator)
    if errorIndication:
        return None
    if errorStatus:
        return None
    for varBind in varBinds:
        return str(varBind[1])
    return None

# Walk

def snmp_walk(target, oid, community='public'):
    results = []
    for (errorIndication,
         errorStatus,
         errorIndex,
         varBinds) in nextCmd(SnmpEngine(),
                              CommunityData(community, mpModel=0),
                              UdpTransportTarget((target, 161)),
                              ContextData(),
                              ObjectType(ObjectIdentity(oid)),
                              lexicographicMode=False):
        if errorIndication:
            return results
        if errorStatus:
            return results
        for varBind in varBinds:
            results.append((str(varBind[0]), str(varBind[1])))
    return results

# Discover hosts via nmap

def nmap_hosts(cidr, max_hosts=128):
    nm = nmap.PortScanner()
    args = '-sn'
    r = nm.scan(hosts=str(cidr), arguments=args)
    hosts = [h for h in r['scan'].keys()]
    return hosts[:max_hosts]

# Build topology

def discover_from_targets(targets, snmp_community='public', max_hosts=128):
    nodes = []
    links = []
    G = nx.Graph()

    # Resolve targets -> list of IPs
    ips = set()
    for t in targets:
        try:
            if '/' in t:
                net = ipaddress.ip_network(t, strict=False)
                for ip in net.hosts():
                    ips.add(str(ip))
            else:
                ips.add(t)
        except Exception:
            ips.add(t)

    # If none provided, return sample
    if not ips:
        here = __import__('os').path.join(__import__('os').path.dirname(__file__), 'sample_data', 'sample_topology.json')
        with open(here) as f:
            return json.load(f)

    # quick nmap ping sweep if many ips
    sample_cidr = list(ips)[:1]
    hosts = []
    for t in sample_cidr:
        try:
            hosts += nmap_hosts(t, max_hosts=max_hosts)
        except Exception:
            hosts.append(t)

    # For each host, try SNMP
    for host in hosts:
        sysname = snmp_get(host, '1.3.6.1.2.1.1.5.0', community=snmp_community)
        sysdescr = snmp_get(host, '1.3.6.1.2.1.1.1.0', community=snmp_community)
        node = {
            'id': host,
            'ip': host,
            'name': sysname or host,
            'desc': sysdescr or '',
            'interfaces': []
        }
        # try getting ifDescr
        try:
            ifs = snmp_walk(host, '1.3.6.1.2.1.2.2.1.2', community=snmp_community)
            for oid, val in ifs:
                node['interfaces'].append({'oid':oid, 'name':val})
        except Exception:
            pass
        nodes.append(node)

    # naive link inference: if nodes share IPs on opposite sides of an LLDP table normally we'd parse LLDP MIB.
    # For demo: create a ring or random links if >1 host
    if len(nodes) > 1:
        for i in range(len(nodes)):
            a = nodes[i]['id']
            b = nodes[(i+1)%len(nodes)]['id']
            links.append({'source': a, 'target': b, 'type':'ethernet'})

    topo = {'nodes': nodes, 'links': links, 'generated': time.time()}
    return topo
