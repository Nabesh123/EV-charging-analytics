/**
 * map.js — EV Charge IQ  |  Tamil Nadu Full Coverage Map
 * ──────────────────────────────────────────────────────
 * • OSRM real road routing (router.project-osrm.org)
 * • /api/stations/all → all 30,000 stations, rendered via MarkerCluster
 * • Leaflet.heat demand heatmap
 * • Live animated EV tracker along route
 * • Efficiency score (A+→D) per station marker
 */

// ── State ─────────────────────────────────────────────────────────
let map            = null;
let clusterGroup   = null;
let routeLayer     = null;
let heatLayer      = null;
let trackerMarker  = null;
let trackerTimer   = null;
let _allStations   = [];
let _heatVisible   = false;
let _clustersVisible = true;

// ── Tamil Nadu city centres (WGS-84) ──────────────────────────────
const TN_COORDS = {
  Chennai:     [13.0827, 80.2707],
  Coimbatore:  [11.0168, 76.9558],
  Madurai:     [9.9252,  78.1198],
  Trichy:      [10.7905, 78.7047],
  Salem:       [11.6643, 78.1460],
  Erode:       [11.3410, 77.7172],
  Vellore:     [12.9165, 79.1325],
  Tirunelveli: [8.7139,  77.7567],
  Thoothukudi: [8.7642,  78.1348],
  Dindigul:    [10.3673, 77.9803],
};

// ── Dense NH road waypoints (multi-point, highway-accurate) ───────
const NH_PATHS = {
  "Chennai-Madurai":      [[13.0827,80.2707],[12.80,79.95],[12.20,79.60],[11.94,79.81],[11.70,79.65],[11.40,79.40],[11.20,79.10],[10.95,78.85],[10.79,78.70],[10.50,78.50],[10.20,78.30],[9.9252,78.1198]],
  "Chennai-Coimbatore":   [[13.0827,80.2707],[12.95,79.80],[12.9165,79.1325],[12.50,78.90],[12.10,78.50],[11.6643,78.1460],[11.45,77.95],[11.3410,77.7172],[11.15,77.30],[11.0168,76.9558]],
  "Chennai-Trichy":       [[13.0827,80.2707],[12.95,79.80],[12.9165,79.1325],[12.50,78.90],[12.10,78.50],[11.6643,78.1460],[11.20,78.40],[10.90,78.60],[10.7905,78.7047]],
  "Chennai-Salem":        [[13.0827,80.2707],[12.9165,79.1325],[12.60,79.00],[12.20,78.80],[11.90,78.60],[11.6643,78.1460]],
  "Chennai-Vellore":      [[13.0827,80.2707],[13.00,79.95],[12.95,79.60],[12.9165,79.1325]],
  "Chennai-Erode":        [[13.0827,80.2707],[12.9165,79.1325],[12.20,78.80],[11.6643,78.1460],[11.50,78.00],[11.3410,77.7172]],
  "Chennai-Dindigul":     [[13.0827,80.2707],[11.9432,79.8083],[10.7905,78.7047],[10.50,78.30],[10.3673,77.9803]],
  "Chennai-Tirunelveli":  [[13.0827,80.2707],[11.9432,79.8083],[10.7905,78.7047],[9.9252,78.1198],[9.40,77.90],[8.7139,77.7567]],
  "Chennai-Thoothukudi":  [[13.0827,80.2707],[11.9432,79.8083],[10.7905,78.7047],[9.9252,78.1198],[9.30,78.05],[8.7642,78.1348]],
  "Coimbatore-Madurai":   [[11.0168,76.9558],[10.70,77.30],[10.50,77.60],[10.3673,77.9803],[10.15,78.05],[9.9252,78.1198]],
  "Coimbatore-Trichy":    [[11.0168,76.9558],[11.3410,77.7172],[11.50,77.90],[11.6643,78.1460],[11.30,78.40],[10.7905,78.7047]],
  "Coimbatore-Salem":     [[11.0168,76.9558],[11.15,77.20],[11.3410,77.7172],[11.50,77.90],[11.6643,78.1460]],
  "Madurai-Trichy":       [[9.9252,78.1198],[10.15,78.15],[10.3673,77.9803],[10.60,78.30],[10.7905,78.7047]],
  "Madurai-Tirunelveli":  [[9.9252,78.1198],[9.50,77.90],[9.10,77.80],[8.7139,77.7567]],
  "Madurai-Thoothukudi":  [[9.9252,78.1198],[9.40,78.15],[9.00,78.15],[8.7642,78.1348]],
  "Trichy-Salem":         [[10.7905,78.7047],[11.05,78.50],[11.30,78.30],[11.6643,78.1460]],
  "Salem-Erode":          [[11.6643,78.1460],[11.55,77.95],[11.45,77.80],[11.3410,77.7172]],
  "Vellore-Salem":        [[12.9165,79.1325],[12.50,78.80],[12.10,78.50],[11.6643,78.1460]],
  "Tirunelveli-Thoothukudi":[[8.7139,77.7567],[8.73,77.90],[8.7642,78.1348]],
  "Erode-Madurai":        [[11.3410,77.7172],[11.00,77.80],[10.70,77.90],[10.3673,77.9803],[10.15,78.05],[9.9252,78.1198]],
  "Dindigul-Coimbatore":  [[10.3673,77.9803],[10.70,77.70],[11.0168,76.9558]],
};

function _routePath(o, d) {
  const k1 = `${o}-${d}`, k2 = `${d}-${o}`;
  if (NH_PATHS[k1]) return NH_PATHS[k1];
  if (NH_PATHS[k2]) return [...NH_PATHS[k2]].reverse();
  const a = TN_COORDS[o] || [13.08,80.27];
  const b = TN_COORDS[d] || [9.93,78.12];
  return Array.from({length:10},(_,i)=>[a[0]+(b[0]-a[0])*i/9, a[1]+(b[1]-a[1])*i/9]);
}

const _routeNames = {
  "Chennai-Madurai":["Chennai","Villupuram","Trichy","Madurai"],
  "Chennai-Coimbatore":["Chennai","Vellore","Salem","Erode","Coimbatore"],
  "Chennai-Trichy":["Chennai","Vellore","Salem","Trichy"],
  "Chennai-Salem":["Chennai","Vellore","Salem"],
  "Chennai-Vellore":["Chennai","Vellore"],
  "Chennai-Erode":["Chennai","Vellore","Salem","Erode"],
  "Chennai-Dindigul":["Chennai","Trichy","Dindigul"],
  "Chennai-Tirunelveli":["Chennai","Trichy","Madurai","Tirunelveli"],
  "Chennai-Thoothukudi":["Chennai","Trichy","Madurai","Thoothukudi"],
  "Coimbatore-Madurai":["Coimbatore","Dindigul","Madurai"],
  "Coimbatore-Trichy":["Coimbatore","Erode","Salem","Trichy"],
  "Coimbatore-Salem":["Coimbatore","Erode","Salem"],
  "Madurai-Trichy":["Madurai","Dindigul","Trichy"],
  "Madurai-Tirunelveli":["Madurai","Tirunelveli"],
  "Madurai-Thoothukudi":["Madurai","Thoothukudi"],
  "Trichy-Salem":["Trichy","Salem"],
  "Salem-Erode":["Salem","Erode"],
  "Vellore-Salem":["Vellore","Salem"],
  "Tirunelveli-Thoothukudi":["Tirunelveli","Thoothukudi"],
};

function _stopNames(o, d) {
  const k1=`${o}-${d}`, k2=`${d}-${o}`;
  if (_routeNames[k1]) return _routeNames[k1];
  if (_routeNames[k2]) return [..._routeNames[k2]].reverse();
  return [o,d];
}

// ── Efficiency score (0–100) ───────────────────────────────────────
function _eff(s) {
  const speed = parseFloat(s.avg_charger_power || s.charging_speed || 85);
  const wait  = parseFloat(s.avg_wait_time || 25);
  const rat   = parseFloat(s.avg_rating || s.rating || 3);
  const dem   = parseFloat(s.avg_demand_index || 0.5);
  const avail = parseInt(s.available_slots || 2);
  const ports = Math.max(parseInt(s.total_ports || s.total_slots || 6), 1);
  const maint = 1 - parseFloat(s.overload_rate || 0);
  return Math.min(100, Math.max(0, Math.round(
    (speed/150)*30 + (1-wait/60)*20 + (rat/5)*20 + (1-dem)*15 + (avail/ports)*10 + maint*5
  )));
}

function _effColor(e) { return e>=70?'#00FFAA':e>=45?'#FFD700':'#FF4757'; }
function _effGrade(e) { return e>=80?'A+':e>=70?'A':e>=60?'B+':e>=50?'B':e>=40?'C':'D'; }
const _demandColor = {Low:'#00FFAA',Medium:'#FFD700',High:'#FF4757'};

// ── Init map ───────────────────────────────────────────────────────
function initMap(id='leafletMap') {
  if (map) { try{map.remove();}catch(e){} map=null; }
  const el = document.getElementById(id);
  if (!el) return null;

  map = L.map(id, { center:[10.85,78.20], zoom:7, preferCanvas:true });

  // CartoDB Dark Matter — matches app theme
  L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
    attribution:'©OpenStreetMap ©CartoDB', subdomains:'abcd', maxZoom:19
  }).addTo(map);

  // TN boundary
  L.polygon([
    [8.04,77.20],[8.08,78.10],[8.40,78.80],[9.00,79.20],
    [10.30,80.35],[11.50,79.90],[12.60,80.25],[13.20,80.30],
    [13.55,79.80],[13.00,77.85],[12.00,77.00],[10.50,76.50],
    [9.20,76.50],[8.04,77.20]
  ],{ color:'#00FFAA', weight:1.5, opacity:0.3, fill:true, fillColor:'#00FFAA', fillOpacity:0.03, dashArray:'5 6' })
  .addTo(map)
  .bindTooltip('Tamil Nadu', { className:'route-label' });

  // City centre labels
  Object.entries(TN_COORDS).forEach(([city,[lat,lon]])=>{
    L.marker([lat,lon],{ icon:L.divIcon({
      html:`<div style="width:7px;height:7px;background:rgba(0,255,170,.5);border:1.5px solid #00FFAA;border-radius:50%"></div>`,
      className:'',iconSize:[7,7],iconAnchor:[3.5,3.5]
    })}).bindTooltip(city,{permanent:false,direction:'right',className:'route-label'}).addTo(map);
  });

  return map;
}

// ── Build marker cluster group ─────────────────────────────────────
function _makeClusterGroup() {
  return L.markerClusterGroup({
    chunkedLoading: true,
    chunkInterval: 200,
    chunkDelay: 50,
    maxClusterRadius: 45,
    disableClusteringAtZoom: 14,
    spiderfyOnMaxZoom: true,
    showCoverageOnHover: false,
    iconCreateFunction(cluster) {
      const markers = cluster.getAllChildMarkers();
      const avgEff  = markers.reduce((s,m)=>s+(m._eff||50),0)/markers.length;
      const col     = _effColor(avgEff);
      const cnt     = cluster.getChildCount();
      const sz      = cnt>500?52:cnt>100?46:40;
      return L.divIcon({
        html:`<div style="
          width:${sz}px;height:${sz}px;
          background:rgba(7,8,15,0.92);
          border:2px solid ${col};
          border-radius:50%;
          display:flex;flex-direction:column;
          align-items:center;justify-content:center;
          box-shadow:0 0 14px ${col}55,0 2px 8px rgba(0,0,0,.6);
        ">
          <span style="font-family:Orbitron,monospace;font-weight:700;font-size:${cnt>999?10:12}px;color:${col};line-height:1">${cnt>999?'1K+':cnt}</span>
          <span style="font-size:7px;color:rgba(255,255,255,.4);line-height:1.2">stns</span>
        </div>`,
        className:'',iconSize:[sz,sz],iconAnchor:[sz/2,sz/2]
      });
    }
  });
}

// ── Plot stations ──────────────────────────────────────────────────
function plotStations(stations) {
  if (!map) return;
  _clearClusters();
  _allStations = stations;

  clusterGroup = _makeClusterGroup();

  stations.forEach((s, i) => {
    const eff   = _eff(s);
    const col   = _effColor(eff);
    const grade = _effGrade(eff);
    const dem   = s.demand_level || 'Low';
    const dc    = _demandColor[dem] || '#00FFAA';
    const isTop = i < 3;
    const topColors = ['#00FFAA','#7C3AFF','#FFD700'];
    const bc    = isTop ? topColors[i] : col;
    const sz    = isTop ? 34 : 24;

    const icon = L.divIcon({
      html:`<div style="
        width:${sz}px;height:${sz}px;
        background:rgba(7,8,15,.92);
        border:2px solid ${bc};
        border-radius:50%;
        display:flex;flex-direction:column;
        align-items:center;justify-content:center;
        box-shadow:0 0 ${isTop?14:7}px ${bc}66;
        position:relative;
      ">
        <span style="font-family:Orbitron,monospace;font-weight:700;font-size:${isTop?11:9}px;color:${bc};line-height:1">${isTop?i+1:grade}</span>
        <div style="position:absolute;bottom:-3px;right:-3px;width:9px;height:9px;background:${dc};border:1px solid rgba(255,255,255,.6);border-radius:50%"></div>
      </div>`,
      className:'',iconSize:[sz,sz],iconAnchor:[sz/2,sz/2]
    });

    const chargerEmoji = s.charger_type==='Ultra Fast DC'?'⚡⚡':s.charger_type==='Slow AC'?'🔌':'⚡';
    const effBar = `<div style="height:3px;background:rgba(255,255,255,.08);border-radius:2px;margin-top:5px"><div style="width:${eff}%;height:100%;background:${col};border-radius:2px"></div></div>`;

    const popup = L.popup({ maxWidth:270, className:'ev-popup' }).setContent(`
      <div style="font-family:'Segoe UI',sans-serif;min-width:220px">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:5px">
          <span style="font-weight:700;font-size:13px;color:${bc}">${chargerEmoji} ${s.station_name||s.name||'Station'}</span>
          <span style="background:${col};color:#07080F;font-size:9px;font-weight:700;padding:2px 6px;border-radius:8px">${grade} ${eff}/100</span>
        </div>
        <div style="font-size:11px;color:#8B90A8;margin-bottom:6px">📍 ${s.city} · ${s.operator||''}</div>
        ${effBar}
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px;font-size:11px;margin-top:7px">
          <span>⚡ ${s.charging_speed||s.avg_charger_power?.toFixed(0)+' kW'||'—'}</span>
          <span>🔌 ${s.charger_type||'—'}</span>
          <span>⏱ ${s.waiting_time||s.avg_wait_time?.toFixed(0)+' min'||'—'}</span>
          <span>🅿 ${s.availability||s.available_slots+'/'+s.total_ports+' ports'||'—'}</span>
          <span>⭐ ${(s.rating||s.avg_rating||0).toFixed(1)}</span>
          <span style="color:${dc}">● ${dem}</span>
        </div>
        ${s.nearby_poi?`<div style="margin-top:6px;font-size:10px;color:#8B90A8">🏢 ${s.nearby_poi}</div>`:''}
        ${s.connector_type?`<div style="font-size:10px;color:#8B90A8">🔌 ${s.connector_type}</div>`:''}
      </div>
    `);

    const marker = L.marker([s.latitude, s.longitude], { icon });
    marker._eff = eff;
    marker.bindPopup(popup);
    clusterGroup.addLayer(marker);
  });

  map.addLayer(clusterGroup);
  console.log(`[map] plotted ${stations.length.toLocaleString()} stations`);
}

// ── Load ALL stations from /api/stations/all ───────────────────────
async function loadAllStations(onProgress) {
  const BATCH_SIZE = 5000;
  const cities = Object.keys(TN_COORDS);
  const all = [];

  try {
    // Try single bulk call first
    const res = await fetch(`http://localhost:5000/api/stations/all?limit=30000`, {
      signal: AbortSignal.timeout(15000)
    });
    if (res.ok) {
      const data = await res.json();
      const stations = data.stations || [];
      if (stations.length > 0) {
        all.push(...stations);
        onProgress && onProgress(all.length, 30000);
      }
    }
  } catch(e) {
    console.warn('[map] bulk load failed, falling back to per-city:', e.message);
    // Fallback: load per city
    for (const city of cities) {
      try {
        const res = await fetch(`http://localhost:5000/api/stations/all?city=${city}&limit=3500`);
        if (res.ok) {
          const data = await res.json();
          all.push(...(data.stations||[]));
          onProgress && onProgress(all.length, 30000);
        }
      } catch(e2) { console.warn(`[map] ${city} failed:`, e2.message); }
    }
  }

  if (all.length > 0) {
    plotStations(all);
    showHeatmap(all);
  }

  return all;
}

// ── Heatmap ───────────────────────────────────────────────────────
function showHeatmap(stations) {
  if (!map) return;
  hideHeatmap();
  if (typeof L.heatLayer === 'undefined') {
    console.warn('[map] Leaflet.heat not loaded');
    return;
  }
  const pts = stations.map(s => [
    s.latitude, s.longitude,
    parseFloat(s.avg_demand_index || 0.5)
  ]);
  heatLayer = L.heatLayer(pts, {
    radius:22, blur:18, maxZoom:12, max:1.0,
    gradient:{ 0.0:'#001a0d', 0.3:'#00FFAA', 0.55:'#FFD700', 0.8:'#FF7700', 1.0:'#FF4757' }
  });
  if (_heatVisible) map.addLayer(heatLayer);
}

function hideHeatmap() {
  if (heatLayer && map) { try{map.removeLayer(heatLayer);}catch(e){} heatLayer=null; }
}

function toggleHeatmap(on) {
  _heatVisible = on;
  if (!map || !heatLayer) return;
  if (on) map.addLayer(heatLayer);
  else map.removeLayer(heatLayer);
}

function toggleClusters(on) {
  _clustersVisible = on;
  if (!map || !clusterGroup) return;
  if (on) map.addLayer(clusterGroup);
  else map.removeLayer(clusterGroup);
}

// ── OSRM real road routing ─────────────────────────────────────────
async function _fetchOSRM(oCoords, dCoords) {
  const [olat,olon] = oCoords;
  const [dlat,dlon] = dCoords;
  const url = `https://router.project-osrm.org/route/v1/driving/${olon},${olat};${dlon},${dlat}?overview=full&geometries=geojson`;
  try {
    const res = await fetch(url, { signal:AbortSignal.timeout(7000) });
    if (!res.ok) throw new Error('OSRM '+res.status);
    const data = await res.json();
    if (data.routes?.[0]) {
      return {
        coords:   data.routes[0].geometry.coordinates.map(([ln,la])=>[la,ln]),
        distance: (data.routes[0].distance/1000).toFixed(1),
        duration: Math.round(data.routes[0].duration/60),
      };
    }
  } catch(e) { console.info('[OSRM] fallback:', e.message); }
  return null;
}

// ── Plot route ─────────────────────────────────────────────────────
async function plotRoute(originCity, destCity, chargingStop=null) {
  if (!map) return;
  _clearRoute();
  routeLayer = L.layerGroup();

  const oC = TN_COORDS[originCity]  || [13.08,80.27];
  const dC = TN_COORDS[destCity]    || [9.93, 78.12];

  // 1. Try OSRM live
  let routeCoords = null, routeInfo = null;
  routeInfo   = await _fetchOSRM(oC, dC);
  routeCoords = routeInfo?.coords || null;

  // 2. Fallback to NH waypoints
  if (!routeCoords || routeCoords.length < 3) {
    routeCoords = _routePath(originCity, destCity);
  }

  // Glow shadow
  L.polyline(routeCoords, { color:'#7C3AFF', weight:10, opacity:0.12 }).addTo(routeLayer);
  // Main road line
  L.polyline(routeCoords, { color:'#00FFAA', weight:4, opacity:0.9, lineJoin:'round', lineCap:'round' }).addTo(routeLayer);
  // Animated dash overlay
  L.polyline(routeCoords, { color:'#ffffff', weight:2, opacity:0.3, dashArray:'10 15', className:'route-animated' }).addTo(routeLayer);

  // Distance label at midpoint
  if (routeInfo?.distance) {
    const mid = routeCoords[Math.floor(routeCoords.length/2)];
    L.marker(mid,{ icon:L.divIcon({
      html:`<div style="background:#111526;border:1px solid rgba(0,255,170,.4);color:#00FFAA;font-family:Orbitron,monospace;font-size:10px;font-weight:700;padding:3px 8px;border-radius:10px;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,.5)">${routeInfo.distance} km · ${routeInfo.duration} min</div>`,
      className:'',iconSize:null,iconAnchor:[45,12]
    })}).addTo(routeLayer);
  }

  // Origin marker
  L.marker(oC,{ icon:L.divIcon({
    html:`<div style="width:20px;height:20px;background:#00FFAA;border:3px solid #fff;border-radius:50%;box-shadow:0 0 16px #00FFAA,0 0 32px rgba(0,255,170,.4)"></div>`,
    className:'',iconSize:[20,20],iconAnchor:[10,10]
  }), zIndexOffset:1000 })
  .bindTooltip(`<b>Start: ${originCity}</b>`,{ permanent:true, direction:'right', className:'route-label' })
  .addTo(routeLayer);

  // Destination marker
  L.marker(dC,{ icon:L.divIcon({
    html:`<div style="width:20px;height:20px;background:#7C3AFF;border:3px solid #fff;border-radius:50%;box-shadow:0 0 16px #7C3AFF,0 0 32px rgba(124,58,255,.4)"></div>`,
    className:'',iconSize:[20,20],iconAnchor:[10,10]
  }), zIndexOffset:1000 })
  .bindTooltip(`<b>End: ${destCity}</b>`,{ permanent:true, direction:'left', className:'route-label' })
  .addTo(routeLayer);

  // Charging stop
  if (chargingStop && TN_COORDS[chargingStop]) {
    L.marker(TN_COORDS[chargingStop],{ icon:L.divIcon({
      html:`<div style="width:28px;height:28px;background:#FFD700;border:3px solid #fff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;box-shadow:0 0 18px #FFD700">⚡</div>`,
      className:'',iconSize:[28,28],iconAnchor:[14,14]
    }), zIndexOffset:999 })
    .bindTooltip(`<b>⚡ Charge: ${chargingStop}</b>`,{ permanent:true, direction:'top', className:'route-label' })
    .addTo(routeLayer);
  }

  // Intermediate city dots
  _stopNames(originCity, destCity).slice(1,-1).forEach(city => {
    if (!TN_COORDS[city]) return;
    L.marker(TN_COORDS[city],{ icon:L.divIcon({
      html:`<div style="width:10px;height:10px;background:rgba(255,215,0,.6);border:1.5px solid #FFD700;border-radius:50%"></div>`,
      className:'',iconSize:[10,10],iconAnchor:[5,5]
    })}).bindTooltip(city,{ permanent:false, direction:'right', className:'route-label' }).addTo(routeLayer);
  });

  routeLayer.addTo(map);
  map.fitBounds(L.latLngBounds(routeCoords), { padding:[60,80] });

  // Start tracker animation
  _startTracker(routeCoords);
  return routeInfo;
}

// ── Live EV tracker ────────────────────────────────────────────────
function _startTracker(path) {
  _stopTracker();
  if (!path || path.length < 2) return;

  trackerMarker = L.marker(path[0],{
    icon: L.divIcon({
      html:`<div style="width:28px;height:28px;background:radial-gradient(circle,#00FFAA,#004422);border:2px solid #fff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;box-shadow:0 0 16px #00FFAA;animation:trackerPulse 1s ease-in-out infinite alternate">🚗</div>`,
      className:'',iconSize:[28,28],iconAnchor:[14,14]
    }),
    zIndexOffset:2000
  }).addTo(map);

  let idx = 0;
  const speed = Math.max(80, Math.round(20000/path.length));
  trackerTimer = setInterval(()=>{
    idx++;
    if (idx >= path.length) { _stopTracker(); return; }
    trackerMarker.setLatLng(path[idx]);
  }, speed);
}

function _stopTracker() {
  if (trackerTimer) { clearInterval(trackerTimer); trackerTimer=null; }
  if (trackerMarker) { try{map.removeLayer(trackerMarker);}catch(e){} trackerMarker=null; }
}

// ── Layer helpers ──────────────────────────────────────────────────
function _clearClusters() {
  _stopTracker();
  if (clusterGroup) { try{map.removeLayer(clusterGroup);}catch(e){} clusterGroup=null; }
}

function _clearRoute() {
  _stopTracker();
  if (routeLayer) { try{map.removeLayer(routeLayer);}catch(e){} routeLayer=null; }
}

function resizeMap() { if (map) setTimeout(()=>map.invalidateSize(),200); }

export {
  initMap, plotStations, plotRoute, resizeMap,
  loadAllStations, toggleHeatmap, toggleClusters,
  showHeatmap, hideHeatmap,
  TN_COORDS,
};