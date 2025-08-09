async function fetchTopology() {
  const r = await fetch('/api/topology');
  return await r.json();
}

function buildCytoscapeData(topo){
  const elements = [];
  topo.nodes.forEach(n => elements.push({ data: { id: n.id, label: n.name } }));
  topo.links.forEach(l => elements.push({ data: { id: l.source + '_' + l.target, source: l.source, target: l.target } }));
  return elements;
}

async function render(){
  const topo = await fetchTopology();
  const elements = buildCytoscapeData(topo);
  const cy = cytoscape({ container: document.getElementById('cy'), elements: elements, style: [
    { selector: 'node', style: { 'label': 'data(label)', 'text-valign':'center', 'background-color':'#0074D9' } },
    { selector: 'edge', style: { 'width': 2, 'line-color': '#999' } }
  ], layout: { name: 'cose' } });

  window.cy = cy;
}

document.getElementById('load-sample').addEventListener('click', async ()=>{
  const f = await fetch('/api/topology');
  const j = await f.json();
  // re-render by reloading page for simplicity
  location.reload();
});

document.getElementById('discover').addEventListener('click', async ()=>{
  const target = document.getElementById('target').value || '127.0.0.1';
  const r = await fetch('/api/discover', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({targets:[target], snmp_community:'public'}) });
  const j = await r.json();
  alert('Discovery finished: ' + JSON.stringify(j));
  render();
});

document.getElementById('export-json').addEventListener('click', ()=>{ window.location='/api/export/json'; });
document.getElementById('export-pt').addEventListener('click', ()=>{ window.location='/api/export/packettracer'; });

render();
