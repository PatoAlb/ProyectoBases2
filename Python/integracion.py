"""
================================================================
TECNOCHICHARRON FESTIVAL 2026
Dashboard Web — Integración PostgreSQL + MongoDB
Flask App · Entrega Final · Bases de Datos 2 · 2026-1
================================================================
Instalar dependencias:
    pip install flask psycopg2-binary pymongo

Ejecutar:
    python app.py

Abrir en el navegador:
    http://localhost:5000
================================================================
"""

from flask import Flask, render_template_string, jsonify, request
import psycopg2
import psycopg2.extras
from pymongo import MongoClient
from datetime import datetime, date
import json

app = Flask(__name__)

# ── Configuración ────────────────────────────────────────────
PG_CONFIG = {
    "host":     "ep-silent-mud-ap4b06n7-pooler.c-7.us-east-1.aws.neon.tech",
    "port":     5432,
    "dbname":   "neondb",
    "user":     "neondb_owner",
    "password": "npg_p1oKu8YdEFPg",
}
MG_URI = "mongodb+srv://PatoAlb:Salchipapa123@cluster0.yq0wjiv.mongodb.net/"
MG_DB  = "Tecnochicharron"

# ── Helpers de conexión ──────────────────────────────────────
def get_pg():
    return psycopg2.connect(**PG_CONFIG)

def get_mg():
    client = MongoClient(MG_URI, serverSelectionTimeoutMS=3000)
    return client[MG_DB]

def serial(obj):
    if isinstance(obj, (datetime, date)):
        return obj.strftime("%Y-%m-%d %H:%M") if isinstance(obj, datetime) else str(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

# ── HTML Template ────────────────────────────────────────────

HTML = r"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tecnochicharron Festival 2026 — Dashboard</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,600;0,9..144,700;1,9..144,300&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --sand:#f5ede0;--sand2:#ede0cc;--sand3:#d9c9b0;--cream:#faf6f0;
    --bark:#5c3d1e;--bark2:#3d2710;--mango:#e8720c;--mango2:#c45c00;
    --sea:#1a6b72;--sea2:#0d4a50;--sea-lt:#d4eaec;
    --tamarind:#8b2635;--tamarind-lt:#f5d5d9;
    --palm:#2d6a2d;--palm-lt:#d4e8d4;
    --text:#2a1a08;--muted:#7a5c3a;--border:#cdb99a;
    --mono:'DM Mono',monospace;--serif:'Fraunces',Georgia,serif;
  }
  *{box-sizing:border-box;margin:0;padding:0;}
  body{background:var(--cream);color:var(--text);font-family:var(--serif);min-height:100vh;}
  body::before{content:'';position:fixed;inset:0;background-image:radial-gradient(var(--sand3) 1px,transparent 1px);background-size:24px 24px;opacity:.5;pointer-events:none;z-index:0;}
  header{position:relative;z-index:10;background:var(--bark);padding:1.75rem 2.5rem;border-bottom:4px solid var(--mango);display:flex;align-items:center;justify-content:space-between;}
  .logo-area h1{font-family:var(--serif);font-size:1.7rem;font-weight:700;color:var(--sand);line-height:1.1;letter-spacing:-.01em;}
  .logo-area h1 em{font-style:italic;color:var(--mango);font-weight:300;}
  .logo-area p{font-family:var(--mono);font-size:.62rem;color:var(--sand3);margin-top:5px;letter-spacing:.12em;text-transform:uppercase;}
  .db-badges{display:flex;gap:.6rem;}
  .badge{display:flex;align-items:center;gap:6px;padding:5px 12px;border-radius:3px;font-family:var(--mono);font-size:.65rem;font-weight:500;letter-spacing:.06em;border:1px solid;}
  .badge.pg{background:#1a3a50;border-color:#4a9bb5;color:#8dd4e8;}
  .badge.mg{background:#2d1a0a;border-color:var(--mango);color:#f0a060;}
  .badge .dot{width:5px;height:5px;border-radius:50%;animation:blink 2s infinite;}
  .badge.pg .dot{background:#8dd4e8;}.badge.mg .dot{background:var(--mango);}
  @keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}
  main{position:relative;z-index:10;max-width:1400px;margin:0 auto;padding:2rem 2.5rem;}
  .tabs{display:flex;gap:3px;margin-bottom:0;}
  .tab-btn{padding:.65rem 1.6rem;background:var(--sand2);border:1px solid var(--border);border-bottom:none;color:var(--muted);font-family:var(--serif);font-size:.88rem;font-weight:600;cursor:pointer;border-radius:6px 6px 0 0;position:relative;transition:all .15s;top:1px;}
  .tab-btn.active{background:var(--cream);color:var(--bark);border-bottom-color:var(--cream);z-index:2;}
  .tab-btn:hover:not(.active){background:var(--sand);color:var(--bark);}
  .tab-content{border:1px solid var(--border);border-radius:0 6px 6px 6px;background:var(--cream);padding:1.75rem;margin-bottom:2rem;}
  .tab-panel{display:none;}.tab-panel.active{display:block;animation:aparece .25s ease;}
  @keyframes aparece{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
  .selector-bar{display:flex;align-items:center;gap:1rem;margin-bottom:1.75rem;padding-bottom:1.25rem;border-bottom:1px dashed var(--border);flex-wrap:wrap;}
  .selector-bar label{font-family:var(--mono);font-size:.65rem;color:var(--muted);text-transform:uppercase;letter-spacing:.1em;}
  select{background:white;border:1px solid var(--border);color:var(--text);font-family:var(--serif);font-size:.85rem;padding:7px 14px;border-radius:4px;cursor:pointer;outline:none;min-width:220px;transition:border-color .15s;}
  select:focus{border-color:var(--mango);}
  .btn{padding:8px 20px;border:none;border-radius:4px;font-family:var(--serif);font-size:.85rem;font-weight:600;cursor:pointer;transition:all .15s;}
  .btn-primary{background:var(--mango);color:white;}
  .btn-primary:hover{background:var(--mango2);}
  .btn-primary:disabled{opacity:.45;cursor:wait;}
  .grid-2{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem;}
  @media(max-width:900px){.grid-2{grid-template-columns:1fr;}}
  .full-width{grid-column:1/-1;}
  .card{background:white;border:1px solid var(--border);border-radius:6px;overflow:hidden;}
  .card-header{padding:.75rem 1.1rem;display:flex;align-items:center;gap:8px;border-bottom:1px solid var(--sand2);background:var(--sand);}
  .source-tag{font-family:var(--mono);font-size:.58rem;font-weight:500;padding:2px 7px;border-radius:2px;letter-spacing:.07em;text-transform:uppercase;border:1px solid;}
  .source-tag.pg{background:#e8f4f8;border-color:#4a9bb5;color:var(--sea2);}
  .source-tag.mg{background:#fdeede;border-color:var(--mango);color:var(--mango2);}
  .card-header h3{font-family:var(--serif);font-size:.9rem;font-weight:600;color:var(--bark);flex:1;}
  .card-body{padding:1.1rem;}
  .info-grid{display:grid;grid-template-columns:auto 1fr;gap:.45rem 1rem;font-size:.83rem;}
  .info-grid .key{font-family:var(--mono);font-size:.62rem;color:var(--muted);text-transform:uppercase;letter-spacing:.07em;padding-top:2px;white-space:nowrap;}
  .info-grid .val{color:var(--text);}
  .info-grid .val.hi{color:var(--mango);font-weight:600;font-style:italic;}
  .info-grid .val.money{color:var(--palm);font-family:var(--mono);font-size:.8rem;}
  .data-table{width:100%;border-collapse:collapse;font-size:.8rem;}
  .data-table th{text-align:left;font-family:var(--mono);font-size:.58rem;color:var(--muted);text-transform:uppercase;letter-spacing:.09em;padding:0 .7rem .55rem;border-bottom:1px solid var(--sand2);}
  .data-table td{padding:.5rem .7rem;border-bottom:1px solid var(--sand);color:var(--text);vertical-align:middle;}
  .data-table tr:last-child td{border-bottom:none;}
  .data-table tr:nth-child(even) td{background:#fdf8f2;}
  .setlist-track{display:flex;align-items:center;gap:12px;padding:.55rem 0;border-bottom:1px solid var(--sand);}
  .setlist-track:last-child{border-bottom:none;}
  .track-num{font-family:var(--mono);font-size:.6rem;color:var(--sand3);width:18px;text-align:right;flex-shrink:0;}
  .track-info{flex:1;min-width:0;}
  .track-title{font-size:.82rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--bark);}
  .track-artist{font-size:.68rem;color:var(--muted);margin-top:1px;font-style:italic;}
  .track-meta{display:flex;gap:5px;flex-shrink:0;}
  .pill{font-family:var(--mono);font-size:.58rem;padding:2px 6px;border-radius:2px;border:1px solid var(--border);color:var(--muted);background:var(--sand);}
  .pill.bpm{border-color:var(--mango);color:var(--mango2);background:#fdeede;}
  .pill.key{border-color:var(--sea);color:var(--sea2);background:var(--sea-lt);}
  .pill.orig{border-color:var(--palm);color:var(--palm);background:var(--palm-lt);}
  .incident-item{padding:.9rem;border-radius:4px;border-left:3px solid;margin-bottom:.65rem;background:white;border-top:1px solid var(--sand2);border-right:1px solid var(--sand2);border-bottom:1px solid var(--sand2);}
  .incident-item:last-child{margin-bottom:0;}
  .incident-item.critica{border-left-color:var(--tamarind);}
  .incident-item.alta{border-left-color:var(--mango);}
  .incident-item.media{border-left-color:#c4930a;}
  .incident-item.baja{border-left-color:var(--palm);}
  .incident-header{display:flex;align-items:center;gap:7px;margin-bottom:5px;}
  .sev-badge{font-family:var(--mono);font-size:.57rem;font-weight:500;padding:1px 7px;border-radius:2px;text-transform:uppercase;letter-spacing:.06em;border:1px solid;}
  .sev-badge.critica{background:var(--tamarind-lt);color:var(--tamarind);border-color:var(--tamarind);}
  .sev-badge.alta{background:#fdeede;color:var(--mango2);border-color:var(--mango);}
  .sev-badge.media{background:#fdf3d0;color:#7a5500;border-color:#c4930a;}
  .sev-badge.baja{background:var(--palm-lt);color:var(--palm);border-color:var(--palm);}
  .tipo-badge{font-family:var(--mono);font-size:.57rem;padding:1px 7px;border-radius:2px;background:var(--sand);border:1px solid var(--border);color:var(--muted);text-transform:uppercase;}
  .incident-desc{font-size:.79rem;color:var(--text);margin-bottom:7px;line-height:1.45;font-style:italic;}
  .incident-actions{border-top:1px dashed var(--sand2);padding-top:7px;}
  .action-item{display:flex;gap:7px;font-size:.72rem;color:var(--muted);padding:2px 0;font-family:var(--mono);}
  .action-item .arrow{color:var(--sea);flex-shrink:0;}
  .resolution{margin-top:5px;font-size:.72rem;color:var(--palm);font-family:var(--mono);}
  .resena-item{padding:.85rem;border-radius:4px;background:#fdf8f2;border:1px solid var(--sand2);margin-bottom:.55rem;}
  .resena-item:last-child{margin-bottom:0;}
  .resena-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;}
  .resena-autor{font-size:.8rem;font-weight:600;color:var(--bark);}
  .stars{color:var(--mango);font-size:.72rem;}
  .resena-texto{font-size:.77rem;color:var(--muted);line-height:1.5;font-style:italic;}
  .resena-tags{display:flex;gap:4px;flex-wrap:wrap;margin-top:5px;}
  .tag{font-family:var(--mono);font-size:.57rem;padding:1px 5px;border-radius:2px;background:var(--sand2);color:var(--muted);border:1px solid var(--border);}
  .resena-resp{margin-top:7px;padding:5px 9px;background:#e8f4f8;border-left:2px solid var(--sea);font-size:.7rem;color:var(--sea2);font-family:var(--mono);}
  .stats-bar{display:flex;gap:.85rem;margin-bottom:1.5rem;flex-wrap:wrap;}
  .stat-chip{background:white;border:1px solid var(--border);border-radius:4px;padding:.65rem 1rem;display:flex;align-items:center;gap:10px;border-top:3px solid var(--mango);}
  .stat-chip .num{font-family:var(--mono);font-size:1.35rem;font-weight:500;line-height:1;color:var(--bark);}
  .stat-chip .lbl{font-size:.65rem;color:var(--muted);line-height:1.3;max-width:80px;font-family:var(--mono);text-transform:uppercase;letter-spacing:.05em;}
  .loading{text-align:center;padding:3rem;color:var(--muted);font-family:var(--mono);font-size:.75rem;}
  .error-msg{background:var(--tamarind-lt);border:1px solid var(--tamarind);border-radius:4px;padding:.9rem 1.1rem;color:var(--tamarind);font-family:var(--mono);font-size:.75rem;}
  .empty{padding:1.5rem;text-align:center;color:var(--muted);font-size:.8rem;font-style:italic;}
  .scroll-box{max-height:360px;overflow-y:auto;}
  .scroll-box::-webkit-scrollbar{width:4px;}
  .scroll-box::-webkit-scrollbar-thumb{background:var(--sand3);border-radius:2px;}
</style>
</head>
<body>

<header>
  <div class="logo-area">
    <h1>Tecnochicharron <em>Festival 2026</em></h1>
    <p>Dashboard de Integración &nbsp;·&nbsp; PostgreSQL + MongoDB &nbsp;·&nbsp; Bases de Datos 2</p>
  </div>
  <div class="db-badges">
    <span class="badge pg"><span class="dot"></span>PostgreSQL</span>
    <span class="badge mg"><span class="dot"></span>MongoDB</span>
  </div>
</header>

<main>
  <div class="tabs">
    <button class="tab-btn active" onclick="showTab('caso1',this)">Caso 1 — Reporte de Artista</button>
    <button class="tab-btn" onclick="showTab('caso2',this)">Caso 2 — Panel de Escenario</button>
  </div>

  <div class="tab-content">

    <!-- CASO 1 -->
    <div class="tab-panel active" id="tab-caso1">
      <div class="selector-bar">
        <label>Artista</label>
        <select id="sel-artista"><option value="">Seleccionar...</option></select>
        <button class="btn btn-primary" onclick="cargarCaso1()" id="btn-caso1">Consultar</button>
      </div>
      <div id="resultado-caso1">
        <div class="loading" style="padding:4rem;color:var(--muted);font-size:.8rem;font-family:var(--mono);text-align:center">
          Selecciona un artista para comenzar
        </div>
      </div>
    </div>

    <!-- CASO 2 -->
    <div class="tab-panel" id="tab-caso2">
      <div class="selector-bar">
        <label>Escenario</label>
        <select id="sel-escenario"><option value="">Seleccionar...</option></select>
        <button class="btn btn-primary" onclick="cargarCaso2()" id="btn-caso2">Consultar</button>
      </div>
      <div id="resultado-caso2">
        <div class="loading" style="padding:4rem;color:var(--muted);font-size:.8rem;font-family:var(--mono);text-align:center">
          Selecciona un escenario para comenzar
        </div>
      </div>
    </div>

  </div>
</main>

<script>
function showTab(id, btn) {
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + id).classList.add('active');
  btn.classList.add('active');
}

function stars(n) { return '★'.repeat(n) + '☆'.repeat(5-n); }
function sevIcon(s) { return {critica:'●',alta:'●',media:'●',baja:'●'}[s]||'●'; }

function setLoading(el) {
  el.innerHTML = '<div class="loading" style="padding:3rem;text-align:center;font-family:var(--mono);font-size:.75rem;color:var(--muted)">Consultando bases de datos...</div>';
}
function showError(el, msg) {
  el.innerHTML = '<div class="error-msg">Error: ' + msg + '</div>';
}

async function init() {
  try {
    const [art, esc] = await Promise.all([
      fetch('/api/artistas').then(r => r.json()),
      fetch('/api/escenarios').then(r => r.json()),
    ]);
    const sa = document.getElementById('sel-artista');
    art.forEach(a => { sa.innerHTML += '<option value="'+a.id+'">'+a.nombre+'</option>'; });
    const se = document.getElementById('sel-escenario');
    esc.forEach(e => { se.innerHTML += '<option value="'+e.id+'">'+e.nombre+'</option>'; });
  } catch(e) { console.error('Error init:', e); }
}

async function cargarCaso1() {
  const id = document.getElementById('sel-artista').value;
  if (!id) return;
  const btn = document.getElementById('btn-caso1');
  const el  = document.getElementById('resultado-caso1');
  btn.disabled = true;
  setLoading(el);
  try {
    const data = await fetch('/api/caso1/' + id).then(r => r.json());
    if (data.error) { showError(el, data.error); return; }
    renderCaso1(el, data);
  } catch(e) { showError(el, e.message); }
  finally { btn.disabled = false; }
}

function renderCaso1(el, d) {
  const a = d.artista, c = d.contrato, pres = d.presentaciones, sets = d.setlists;

  let html = '<div class="stats-bar">'
    + chip(pres.length, 'Presentaciones')
    + chip(c ? '$'+Number(c.monto_pago).toLocaleString('es-CO') : '—', 'Monto contrato')
    + chip(sets.length, 'Setlists en MG')
    + chip(sets.reduce((s,sl)=>s+(sl.canciones||[]).length,0), 'Canciones totales')
    + '</div>';

  html += '<div class="grid-2">';

  // Artista
  html += card('pg','Datos del Artista', infoGrid([
    ['Nombre artístico', '<span class="hi">'+a.nombre_artistico+'</span>'],
    ['Nombre real', a.nombre_real||'—'],
    ['Nacionalidad', a.nacionalidad],
    ['Género', a.genero_musical],
    ['Tipo', a.tipo_artista],
    ['Manager', a.contacto_manager||'—'],
  ]));

  // Contrato
  html += card('pg','Contrato Vigente', c ? infoGrid([
    ['ID', '#'+c.id_contrato],
    ['Monto', '<span class="money">$'+Number(c.monto_pago).toLocaleString('es-CO')+' '+c.moneda+'</span>'],
    ['Firma', c.fecha_firma],
    ['Vencimiento', c.fecha_vencimiento],
    ['Estado', '<span class="hi">'+c.estado.toUpperCase()+'</span>'],
  ]) : '<div class="empty">Sin contrato activo</div>');

  // Presentaciones
  html += '<div class="card full-width"><div class="card-header"><span class="source-tag pg">PostgreSQL</span><h3>Presentaciones Programadas</h3></div><div class="card-body">';
  if (pres.length) {
    html += '<table class="data-table"><thead><tr><th>Fecha</th><th>Inicio</th><th>Fin</th><th>Duración</th><th>Escenario</th><th>Estado</th></tr></thead><tbody>';
    pres.forEach(p => {
      html += '<tr><td>'+p.fecha+'</td><td style="font-family:var(--mono)">'+p.hora_inicio+'</td><td style="font-family:var(--mono)">'+p.hora_fin+'</td><td>'+p.duracion_min+' min</td><td>'+p.nombre_escenario+'</td><td><span style="color:var(--palm);font-family:var(--mono);font-size:.7rem">'+p.estado+'</span></td></tr>';
    });
    html += '</tbody></table>';
  } else html += '<div class="empty">Sin presentaciones</div>';
  html += '</div></div>';

  html += '</div>';

  // Setlists
  sets.forEach(sl => {
    const canciones = (sl.canciones||[]).sort((a,b)=>a.orden-b.orden);
    html += '<div class="card" style="margin-top:1.25rem"><div class="card-header"><span class="source-tag mg">MongoDB</span><h3>Setlist &mdash; '+sl.escenario+' &nbsp;·&nbsp; '+(sl.fecha||'').split('T')[0]+'</h3><span style="font-family:var(--mono);font-size:.62rem;color:var(--muted);margin-left:auto">'+sl.duracion_total_min+' min &nbsp;·&nbsp; '+canciones.length+' tracks</span></div><div class="card-body">';
    if (sl.notas_dj) html += '<div style="font-size:.75rem;color:var(--mango2);margin-bottom:.8rem;font-family:var(--mono);font-style:italic">Notas: '+sl.notas_dj+'</div>';
    html += '<div class="scroll-box">';
    canciones.forEach(c => {
      html += '<div class="setlist-track"><span class="track-num">'+c.orden+'</span><div class="track-info"><div class="track-title">'+c.titulo+'</div><div class="track-artist">'+c.artista_original+'</div></div><div class="track-meta">'
        +(c.bpm?'<span class="pill bpm">'+c.bpm+' BPM</span>':'')
        +(c.key_musical?'<span class="pill key">'+c.key_musical+'</span>':'')
        +(c.es_original?'<span class="pill orig">original</span>':'')
        +'<span class="pill">'+Math.floor(c.duracion_seg/60)+':'+String(c.duracion_seg%60).padStart(2,'0')+'</span></div></div>';
    });
    html += '</div></div></div>';
  });

  el.innerHTML = html;
}

async function cargarCaso2() {
  const id = document.getElementById('sel-escenario').value;
  if (!id) return;
  const btn = document.getElementById('btn-caso2');
  const el  = document.getElementById('resultado-caso2');
  btn.disabled = true;
  setLoading(el);
  try {
    const data = await fetch('/api/caso2/' + id).then(r => r.json());
    if (data.error) { showError(el, data.error); return; }
    renderCaso2(el, data);
  } catch(e) { showError(el, e.message); }
  finally { btn.disabled = false; }
}

function renderCaso2(el, d) {
  const esc=d.escenario, st=d.staff, pres=d.presentaciones, inc=d.incidentes, res=d.resenas;
  const promRes = res.length ? (res.reduce((s,r)=>s+r.calificacion_general,0)/res.length).toFixed(1) : '—';

  let html = '<div class="stats-bar">'
    + chip(esc.capacidad_max.toLocaleString('es-CO'), 'Capacidad')
    + chip(st.length, 'Staff activo')
    + chip(pres.length, 'Presentaciones')
    + chip(inc.length, 'Incidentes')
    + chip(promRes+' ★', 'Prom. reseñas')
    + '</div>';

  html += '<div class="grid-2">';

  html += card('pg','Datos del Escenario', infoGrid([
    ['Nombre','<span class="hi">'+esc.nombre_escenario+'</span>'],
    ['Capacidad', esc.capacidad_max.toLocaleString('es-CO')+' personas'],
    ['Sonido', esc.tipo_sonido||'—'],
    ['Zona', esc.ubicacion_zona||'—'],
    ['Principal', esc.es_principal?'Sí':'No'],
  ]));

  let staffBody = '<div class="scroll-box"><table class="data-table"><thead><tr><th>Nombre</th><th>Rol</th><th>Turno</th></tr></thead><tbody>';
  st.forEach(s => { staffBody += '<tr><td>'+s.nombre_completo+'</td><td>'+s.rol+'</td><td style="font-family:var(--mono);font-size:.7rem;color:var(--mango2)">'+s.turno+'</td></tr>'; });
  staffBody += '</tbody></table></div>';
  html += card('pg','Staff Activo ('+st.length+')', staffBody);

  let presBody = '<table class="data-table"><thead><tr><th>Fecha</th><th>Inicio</th><th>Fin</th><th>Artista</th><th>Estado</th></tr></thead><tbody>';
  pres.forEach(p => { presBody += '<tr><td>'+p.fecha+'</td><td style="font-family:var(--mono)">'+p.inicio+'</td><td style="font-family:var(--mono)">'+p.fin+'</td><td style="font-weight:600">'+p.nombre_artistico+'</td><td><span style="font-family:var(--mono);font-size:.7rem;color:var(--palm)">'+p.estado+'</span></td></tr>'; });
  presBody += '</tbody></table>';
  html += '<div class="card full-width"><div class="card-header"><span class="source-tag pg">PostgreSQL</span><h3>Programación del Escenario</h3></div><div class="card-body">'+presBody+'</div></div>';

  html += '</div>';

  html += '<div class="grid-2" style="margin-top:1.25rem">';

  // Incidentes
  let incBody = '<div class="scroll-box">';
  if (!inc.length) incBody += '<div class="empty">Sin incidentes registrados</div>';
  inc.forEach(i => {
    const acciones = i.acciones_tomadas||[];
    incBody += '<div class="incident-item '+i.severidad+'">'
      +'<div class="incident-header"><span class="sev-badge '+i.severidad+'">'+i.severidad+'</span><span class="tipo-badge">'+i.tipo_incidente+'</span><span style="font-family:var(--mono);font-size:.62rem;color:var(--muted);margin-left:auto">'+String(i.fecha_hora||'').substr(0,16)+'</span></div>'
      +'<div class="incident-desc">'+i.descripcion+'</div>';
    if (acciones.length) {
      incBody += '<div class="incident-actions">';
      acciones.forEach(a => { incBody += '<div class="action-item"><span class="arrow">→</span><span>'+a.accion+' <span style="color:var(--sea)">['+a.responsable+']</span></span></div>'; });
      incBody += '</div>';
    }
    if (i.resolucion_final) incBody += '<div class="resolution">✔ '+i.resolucion_final+'</div>';
    incBody += '</div>';
  });
  incBody += '</div>';
  html += card('mg','Reportes de Incidentes ('+inc.length+')', incBody);

  // Reseñas
  let resBody = '<div class="scroll-box">';
  if (!res.length) resBody += '<div class="empty">Sin reseñas registradas</div>';
  res.slice(0,8).forEach(r => {
    resBody += '<div class="resena-item"><div class="resena-header"><span class="resena-autor">'+(r.nombre_asistente||'Anónimo')+'</span><span class="stars">'+stars(r.calificacion_general)+'</span></div>'
      +'<div class="resena-texto">"'+(r.comentario||'')+'"</div>';
    if (r.tags&&r.tags.length) resBody += '<div class="resena-tags">'+r.tags.map(t=>'<span class="tag">#'+t+'</span>').join('')+'</div>';
    if (r.respuesta_staff) resBody += '<div class="resena-resp">Staff: '+r.respuesta_staff.mensaje+'</div>';
    resBody += '</div>';
  });
  resBody += '</div>';
  html += card('mg','Reseñas del Público ('+res.length+')', resBody);

  html += '</div>';
  el.innerHTML = html;
}

function chip(num, lbl) {
  return '<div class="stat-chip"><div class="num">'+num+'</div><div class="lbl">'+lbl+'</div></div>';
}
function card(source, title, body) {
  return '<div class="card"><div class="card-header"><span class="source-tag '+source+'">'+source.toUpperCase()+'</span><h3>'+title+'</h3></div><div class="card-body">'+body+'</div></div>';
}
function infoGrid(rows) {
  return '<div class="info-grid">'+rows.map(([k,v])=>'<span class="key">'+k+'</span><span class="val">'+v+'</span>').join('')+'</div>';
}

init();
</script>
</body>
</html>
"""


# ── API endpoints

# ── API endpoints ────────────────────────────────────────────

@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/api/artistas")
def api_artistas():
    try:
        conn = get_pg()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT id_artista AS id, nombre_artistico AS nombre FROM artistas ORDER BY nombre_artistico")
        data = cur.fetchall()
        cur.close(); conn.close()
        return jsonify([dict(r) for r in data])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/escenarios")
def api_escenarios():
    try:
        conn = get_pg()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT id_escenario AS id, nombre_escenario AS nombre FROM escenarios ORDER BY id_escenario")
        data = cur.fetchall()
        cur.close(); conn.close()
        return jsonify([dict(r) for r in data])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/caso1/<int:id_artista>")
def api_caso1(id_artista):
    try:
        conn = get_pg()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        mg   = get_mg()

        # Artista
        cur.execute("SELECT * FROM artistas WHERE id_artista = %s", (id_artista,))
        artista = dict(cur.fetchone() or {})
        if not artista:
            return jsonify({"error": f"Artista id={id_artista} no encontrado"}), 404

        # Convierte fecha_registro a string
        if "fecha_registro" in artista:
            artista["fecha_registro"] = str(artista["fecha_registro"])

        # Contrato activo
        cur.execute("""
            SELECT id_contrato, monto_pago, moneda,
                   fecha_firma::text, fecha_vencimiento::text, estado
              FROM contratos
             WHERE id_artista = %s AND estado = 'activo'
             ORDER BY fecha_firma DESC LIMIT 1
        """, (id_artista,))
        row = cur.fetchone()
        contrato = dict(row) if row else None
        if contrato:
            contrato["monto_pago"] = float(contrato["monto_pago"])

        # Presentaciones
        cur.execute("""
            SELECT DATE(p.inicio)               AS fecha,
                   TO_CHAR(p.inicio,'HH24:MI')  AS hora_inicio,
                   TO_CHAR(p.fin,'HH24:MI')     AS hora_fin,
                   p.duracion_min,
                   e.nombre_escenario,
                   p.estado
              FROM presentaciones p
              JOIN escenarios e ON e.id_escenario = p.id_escenario
             WHERE p.id_artista = %s
             ORDER BY p.inicio
        """, (id_artista,))
        pres = [dict(r) for r in cur.fetchall()]
        for p in pres:
            p["fecha"] = str(p["fecha"])

        # Setlists (MongoDB)
        setlists = list(mg.setlists.find(
            {"id_artista_pg": id_artista}, {"_id": 0}
        ).sort("fecha", 1))
        for sl in setlists:
            if "fecha" in sl and hasattr(sl["fecha"], "strftime"):
                sl["fecha"] = sl["fecha"].strftime("%Y-%m-%d")

        cur.close(); conn.close()
        return jsonify({
            "artista":        artista,
            "contrato":       contrato,
            "presentaciones": pres,
            "setlists":       setlists,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/caso2/<int:id_escenario>")
def api_caso2(id_escenario):
    try:
        conn = get_pg()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        mg   = get_mg()

        # Escenario
        cur.execute("SELECT * FROM escenarios WHERE id_escenario = %s", (id_escenario,))
        esc = dict(cur.fetchone() or {})
        if not esc:
            return jsonify({"error": f"Escenario id={id_escenario} no encontrado"}), 404

        # Staff
        cur.execute("""
            SELECT nombre_completo, rol, turno, contacto
              FROM staff WHERE id_escenario = %s AND activo = TRUE
             ORDER BY turno, rol
        """, (id_escenario,))
        staff = [dict(r) for r in cur.fetchall()]

        # Presentaciones
        cur.execute("""
            SELECT DATE(p.inicio)               AS fecha,
                   TO_CHAR(p.inicio,'HH24:MI')  AS inicio,
                   TO_CHAR(p.fin,'HH24:MI')     AS fin,
                   a.nombre_artistico,
                   p.estado
              FROM presentaciones p
              JOIN artistas a ON a.id_artista = p.id_artista
             WHERE p.id_escenario = %s ORDER BY p.inicio
        """, (id_escenario,))
        pres = [dict(r) for r in cur.fetchall()]
        for p in pres:
            p["fecha"] = str(p["fecha"])

        # Incidentes (MongoDB)
        incidentes = list(mg.reportes_incidentes.find(
            {"id_escenario_pg": id_escenario}, {"_id": 0}
        ).sort("fecha_hora", 1))
        for inc in incidentes:
            if "fecha_hora" in inc and hasattr(inc["fecha_hora"], "strftime"):
                inc["fecha_hora"] = inc["fecha_hora"].strftime("%Y-%m-%d %H:%M")
            for acc in inc.get("acciones_tomadas", []):
                if "hora" in acc and hasattr(acc["hora"], "strftime"):
                    acc["hora"] = acc["hora"].strftime("%Y-%m-%d %H:%M")

        # Reseñas (MongoDB)
        resenas = list(mg.resenas_publico.find(
            {"id_escenario_pg": id_escenario, "visible": True},
            {"_id": 0}
        ).sort("calificacion_general", -1))
        for r in resenas:
            if "fecha_resena" in r and hasattr(r["fecha_resena"], "strftime"):
                r["fecha_resena"] = r["fecha_resena"].strftime("%Y-%m-%d")
            if "respuesta_staff" in r and r["respuesta_staff"]:
                rs = r["respuesta_staff"]
                if "fecha" in rs and hasattr(rs["fecha"], "strftime"):
                    rs["fecha"] = rs["fecha"].strftime("%Y-%m-%d")

        cur.close(); conn.close()
        return jsonify({
            "escenario":      esc,
            "staff":          staff,
            "presentaciones": pres,
            "incidentes":     incidentes,
            "resenas":        resenas,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  TECNOCHICHARRON FESTIVAL 2026 — Dashboard Web")
    print("="*55)
    print("  Abre en tu navegador: http://localhost:5000")
    print("="*55 + "\n")
    app.run(debug=True, port=5000)
