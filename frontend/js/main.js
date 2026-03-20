import { renderHourlyChart, renderCityChart, renderDemandDonut } from './charts.js';
import { initMap, plotStations, plotRoute, resizeMap, TN_COORDS } from './map.js';

// ─── STATE ──────────────────────────────────────────────────────
let mapInstance = null;
let state = { result: null };

const CITIES = ["Chennai","Coimbatore","Madurai","Trichy","Salem","Erode","Vellore","Tirunelveli","Thoothukudi","Dindigul"];

// ─── NAV ────────────────────────────────────────────────────────
function navigate(view) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById(`view-${view}`)?.classList.add('active');
  document.querySelector(`[data-view="${view}"]`)?.classList.add('active');
  if (view === 'map') {
    setTimeout(() => resizeMap(), 300);
    setTimeout(async () => {
      const cntEl = document.getElementById('mapStationCount');
      const btnEl = document.getElementById('btnLoadAll');
      if (cntEl) cntEl.textContent = 'Loading…';
      if (btnEl) { btnEl.textContent = '⏳ Loading…'; btnEl.disabled = true; }
      try {
        const { loadAllStations } = await import('./map.js');
        const stations = await loadAllStations((loaded, total) => {
          if (cntEl) cntEl.textContent = loaded.toLocaleString() + ' / ' + total.toLocaleString();
        });
        if (cntEl) cntEl.textContent = stations.length.toLocaleString() + ' stations loaded';
        if (btnEl) { btnEl.textContent = '✅ ' + stations.length.toLocaleString() + ' Loaded'; }
      } catch(e) {
        if (cntEl) cntEl.textContent = 'Backend offline';
        if (btnEl) { btnEl.textContent = '🔄 Retry'; btnEl.disabled = false; }
      }
    }, 500);
  }
  if (view === 'analytics') loadAnalytics();
}
document.querySelectorAll('.nav-item').forEach(item => item.addEventListener('click', () => navigate(item.dataset.view)));

// ─── TOAST ──────────────────────────────────────────────────────
function toast(msg, type = 'info') {
  const icons = { success:'✅', error:'❌', info:'⚡' };
  const c = document.getElementById('toastContainer');
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `<span>${icons[type]}</span><span>${msg}</span>`;
  c.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

function setLoading(on) {
  document.getElementById('loadingOverlay').style.display = on ? 'flex' : 'none';
}

// ─── FORM SUBMIT ────────────────────────────────────────────────
document.getElementById('predictForm')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const payload = Object.fromEntries(fd.entries());
  ['speed','battery_capacity','current_charge_pct','remaining_power_kwh','efficiency','hour']
    .forEach(k => { if (payload[k]) payload[k] = parseFloat(payload[k]); });
  payload.weekend = [0,6].includes(new Date().getDay()) ? 1 : 0;
  payload.hour = payload.hour || new Date().getHours();

  setLoading(true);
  try {
    const res = await fetch('http://localhost:5000/api/predict', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(res.status);
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    state.result = data;
    renderAll(data, payload);
    toast('Analysis complete!', 'success');
  } catch(err) {
    console.warn('Backend offline, using demo:', err);
    const demo = makeDemoResult(payload);
    state.result = demo;
    renderAll(demo, payload);
    toast('Demo mode — start backend for live data', 'info');
  } finally {
    setLoading(false);
    navigate('results');
    document.getElementById('resultDot').style.display = 'flex';
  }
});

// ─── DEMO DATA ──────────────────────────────────────────────────
function makeDemoResult(p) {
  const pct  = parseFloat(p.current_charge_pct || 65);
  const cap  = parseFloat(p.battery_capacity || 60);
  const eff  = parseFloat(p.efficiency || 6.5);
  const orig = p.current_location || 'Chennai';
  const dest = p.destination || 'Madurai';
  const ROAD = {"Chennai-Madurai":462,"Chennai-Coimbatore":500,"Chennai-Trichy":330,
    "Chennai-Salem":340,"Chennai-Erode":430,"Chennai-Vellore":138,"Chennai-Tirunelveli":620,
    "Chennai-Thoothukudi":640,"Chennai-Dindigul":430,"Coimbatore-Madurai":210,
    "Madurai-Trichy":140,"Madurai-Tirunelveli":160,"Madurai-Thoothukudi":140};
  const dist = ROAD[`${orig}-${dest}`] || ROAD[`${dest}-${orig}`] || 250;
  const lr   = Math.round(cap*(pct/100)*eff*0.91);
  const xgb  = Math.round(cap*(pct/100)*eff*0.97);
  const final= Math.round(lr*0.35+xgb*0.65);
  const canReach = final >= dist;
  const wpts = {"Chennai-Madurai":["Chennai","Villupuram","Trichy","Madurai"],
    "Chennai-Coimbatore":["Chennai","Vellore","Salem","Erode","Coimbatore"],
    "Chennai-Trichy":["Chennai","Vellore","Salem","Trichy"],
    "Coimbatore-Madurai":["Coimbatore","Dindigul","Madurai"],
    "Madurai-Tirunelveli":["Madurai","Tirunelveli"]};
  const waypoints = wpts[`${orig}-${dest}`] || wpts[`${dest}-${orig}`]?.reverse() || [orig,dest];
  const oc = TN_COORDS[orig] || [13.08,80.27];
  const dc = TN_COORDS[dest] || [9.93,78.12];

  return {
    range_prediction:{linear_regression:lr,xgboost:xgb,final_range:final},
    energy_consumption:parseFloat((1/eff).toFixed(4)),
    can_reach_destination:canReach,
    demand_forecast:{expected_vehicles:Math.round(Math.random()*80+30),demand_index:0.58+Math.random()*0.2,peak_load:Math.random()>0.5},
    recommended_stations:[
      {name:'EV_Station_1865',station_id:1865,city:orig,operator:'Tata Power',latitude:oc[0]+0.05,longitude:oc[1]+0.05,distance_km:0.3,waiting_time:'18 min',charger_type:'Ultra Fast DC',connector_type:'CCS',availability:'3/6 ports',demand_level:'Low',rating:4.2,charging_speed:'126 kW',nearby_poi:'Mall'},
      {name:'EV_Station_0421',station_id:421,city:orig,operator:'ChargeZone',latitude:oc[0]-0.08,longitude:oc[1]+0.09,distance_km:1.4,waiting_time:'30 min',charger_type:'Fast DC',connector_type:'CCS',availability:'1/5 ports',demand_level:'Medium',rating:3.5,charging_speed:'107 kW',nearby_poi:'Highway'},
      {name:'EV_Station_0987',station_id:987,city:dest,operator:'Ather',latitude:dc[0]+0.04,longitude:dc[1]-0.03,distance_km:dist*0.8,waiting_time:'42 min',charger_type:'Fast DC',connector_type:'Type2',availability:'2/4 ports',demand_level:'High',rating:3.0,charging_speed:'85 kW',nearby_poi:'Hospital'},
    ],
    route_summary:{distance:`${dist} km`,estimated_time:`${Math.round(dist/55*60)} min`,battery_on_arrival:`${Math.max(10,pct-35)}%`,can_reach:canReach,waypoints},
    charging_plan:{required:!canReach,optimal_stop:canReach?null:'EV_Station_0421',optimal_stop_city:orig,charging_time:'35 min',charge_to:'80%',charger_type:'Fast DC'},
    cost_analysis:{energy_kwh:parseFloat((dist*0.163).toFixed(2)),price_per_kwh:15.0,charging_cost:`₹${(dist*0.163*15).toFixed(2)}`,total_trip_cost:`₹${(dist*0.163*15).toFixed(2)}`},
    infrastructure_insights:{
      high_demand_stations:[{station:'EV_Station_1742',city:'Trichy',operator:'Tata Power',avg_demand:0.84,avg_rating:3.1},{station:'EV_Station_0338',city:'Madurai',operator:'ChargeZone',avg_demand:0.79,avg_rating:3.4}],
      low_utilization_stations:[{city:'Dindigul',avg_utilization:18.4},{city:'Erode',avg_utilization:22.1}],
      peak_hour:18,
      optimization_suggestion:'Peak demand 08:00–10:00 & 17:00–20:00. Trichy has highest utilization (78%). Recommend 14 new fast-chargers on NH-38 & NH-44 corridors and dynamic pricing incentives during off-peak hours.',
    },
  };
}

window.fillDemo = function() {
  const f = {battery_capacity:60,current_charge_pct:65,remaining_power_kwh:39,efficiency:6.5,speed:80,hour:9};
  Object.entries(f).forEach(([k,v]) => { const el=document.getElementById(k); if(el) el.value=v; });
  window.onChargeChange && window.onChargeChange(65);
  toast('Demo values loaded!','info');
};

// ─── RENDER ALL ─────────────────────────────────────────────────
function renderAll(data, payload) {
  const rp  = data.range_prediction;
  const pct = parseFloat(payload?.current_charge_pct || 65);

  // KPIs
  setHtml('rp-final', rp.final_range + ' km');
  setHtml('rp-lr', rp.linear_regression + ' km');
  setHtml('rp-xgb', rp.xgboost + ' km');
  setHtml('rp-reach', data.can_reach_destination
    ? '<span style="color:var(--c1)">✓ Yes</span>'
    : '<span style="color:#FF4757">✗ Stop needed</span>');
  setHtml('rp-energy', data.energy_consumption + ' kWh/km');

  window.drawArc && window.drawArc('resultArc', pct, 'lg');

  // Range bars
  const dDist = parseFloat(data.route_summary?.distance) || 200;
  const maxKm = Math.max(rp.final_range, dDist) * 1.1;
  const rPct  = Math.min(100, (rp.final_range / maxKm) * 100);
  const dPct  = Math.min(100, (dDist / maxKm) * 100);
  setStyle('rangeBarFill', `width:${rPct}%`);
  setStyle('distBarFill', `width:${dPct}%`);
  setHtml('rangeBarVal', rp.final_range + ' km');
  setHtml('distBarVal', data.route_summary?.distance || '—');

  // Sidebar
  const sv = document.getElementById('sv-range'); if(sv) sv.textContent = rp.final_range;
  const sc = document.getElementById('sv-charge'); if(sc) sc.textContent = Math.round(pct)+'%';

  // Demand
  const df = data.demand_forecast;
  const canvas = document.getElementById('demandDonut');
  if (canvas) renderDemandDonut(canvas, df.demand_index || 0.5);
  setHtml('demandPct', Math.round((df.demand_index||0.5)*100)+'%');
  setHtml('demand-vehicles', df.expected_vehicles);
  setHtml('demand-peak', df.peak_load
    ? '<span style="background:rgba(255,71,87,.15);color:#FF4757;border:1px solid rgba(255,71,87,.3);padding:3px 8px;border-radius:6px;font-size:11px;font-weight:700">⚠ PEAK LOAD</span>'
    : '<span style="background:rgba(0,255,170,.1);color:var(--c1);border:1px solid rgba(0,255,170,.25);padding:3px 8px;border-radius:6px;font-size:11px;font-weight:700">✓ NORMAL</span>');

  renderStations(data.recommended_stations||[]);
  renderRoute(data, payload);
  renderCost(data.cost_analysis);
  renderInfra(data.infrastructure_insights);
  updateMap(data, payload);

  const vt = document.getElementById('vehicle_type')?.value||'car';
  setHtml('resultSub', `${vt==='bike'?'🏍':'🚗'} ${payload?.current_location||''} → ${payload?.destination||''} · ${data.route_summary?.distance||'—'}`);
}

function renderStations(stations) {
  const c = document.getElementById('stationsContainer');
  if (!c) return;
  if (!stations.length) { c.innerHTML='<div class="empty-panel"><div class="ep-icon">📡</div><div>No stations found</div></div>'; return; }
  const rankCls=['r1','r2','r3'];
  c.innerHTML = stations.map((s,i) => `
    <div class="station-card" style="animation-delay:${i*0.1}s">
      <div class="sc-rank ${rankCls[i]||'r3'}">${i+1}</div>
      <div class="sc-info">
        <div class="sc-name">${s.name}</div>
        <div class="sc-city">📍 ${s.city} · ${s.operator||''} · ${s.distance_km} km</div>
        <div class="sc-tags">
          <span class="sc-tag">⚡ ${s.charging_speed}</span>
          <span class="sc-tag">🔌 ${s.charger_type}</span>
          <span class="sc-tag">⏱ ${s.waiting_time}</span>
          <span class="sc-tag">🅿 ${s.availability}</span>
          <span class="sc-tag">⭐ ${s.rating}</span>
          ${s.nearby_poi ? `<span class="sc-tag">🏢 ${s.nearby_poi}</span>` : ''}
        </div>
      </div>
      <div class="sc-demand ${s.demand_level}">${s.demand_level}</div>
    </div>`).join('');
}

function renderRoute(data, payload) {
  const rs = data.route_summary;
  const cp = data.charging_plan;
  setHtml('route-dist', rs.distance);
  setHtml('route-time', rs.estimated_time);
  setHtml('route-battery', rs.battery_on_arrival);

  const alert = document.getElementById('chargingAlert');
  if (alert) {
    if (cp.required) {
      alert.className='charge-alert required';
      alert.innerHTML=`<span class="ca-icon">⚡</span><div class="ca-body"><div class="ca-title" style="color:var(--c3)">Charging Stop Required</div><div class="ca-detail">Stop at <strong>${cp.optimal_stop}</strong> · ${cp.charging_time} · ${cp.charger_type||'Fast DC'} → ${cp.charge_to||'80%'}</div></div>`;
    } else {
      alert.className='charge-alert ok';
      alert.innerHTML=`<span class="ca-icon">✅</span><div class="ca-body"><div class="ca-title" style="color:var(--c1)">Direct Route — No Stop Needed</div><div class="ca-detail">Battery sufficient for entire ${rs.distance} journey.</div></div>`;
    }
  }

  const tl = document.getElementById('routeTimeline');
  if (tl) {
    const vt = document.getElementById('vehicle_type')?.value||'car';
    const icon = vt==='bike'?'🏍':'🚗';
    const waypoints = rs.waypoints||[payload?.current_location||'Origin', payload?.destination||'Destination'];
    const orig = waypoints[0]; const dest = waypoints[waypoints.length-1];

    // Show intermediate waypoints
    const midPoints = waypoints.slice(1,-1).map(w => `
      <div class="rtl-step">
        <div class="rtl-dot" style="background:rgba(255,215,0,.1);border-color:rgba(255,215,0,.5);font-size:10px">🛣</div>
        <div class="rtl-info"><div class="rtl-title" style="font-size:12px">${w}</div><div class="rtl-sub">Via NH corridor</div></div>
      </div>`).join('');

    const stopHtml = cp.required ? `
      <div class="rtl-step">
        <div class="rtl-dot charge">⚡</div>
        <div class="rtl-info">
          <div class="rtl-title">${cp.optimal_stop}</div>
          <div class="rtl-sub">${cp.charger_type||'Fast DC'} · ${cp.charging_time} · ${cp.charge_to||'80%'}</div>
        </div>
      </div>` : '';

    tl.innerHTML = `
      <div class="rtl-step">
        <div class="rtl-dot origin">${icon}</div>
        <div class="rtl-info"><div class="rtl-title">${orig}</div><div class="rtl-sub">Starting point</div></div>
      </div>
      ${midPoints}
      ${stopHtml}
      <div class="rtl-step">
        <div class="rtl-dot dest">🏁</div>
        <div class="rtl-info"><div class="rtl-title">${dest}</div><div class="rtl-sub">Arrival · ${rs.battery_on_arrival} remaining</div></div>
      </div>`;
  }
}

function renderCost(ca) {
  setHtml('cost-energy-kwh', ca.energy_kwh+' kWh');
  setHtml('cost-price', '₹'+ca.price_per_kwh+'/kWh');
  setHtml('cost-charging', ca.charging_cost);
  setHtml('cost-total', ca.total_trip_cost);
}

function renderInfra(ii) {
  if (!ii) return;
  setHtml('opt-suggestion', ii.optimization_suggestion||'—');
  const hd = document.getElementById('highDemandList');
  if (hd) hd.innerHTML=(ii.high_demand_stations||[]).map((s,i)=>`
    <div class="il-item">
      <div class="il-rank">${i+1}</div>
      <div style="flex:1"><div class="il-label">${s.station||'—'}</div><div class="il-sub">${s.city} · ${s.operator||''}</div></div>
      <span class="il-val" style="color:#FF4757">${((s.avg_demand||0)*100).toFixed(0)}%</span>
    </div>`).join('');
  const lu = document.getElementById('lowUtilList');
  if (lu) lu.innerHTML=(ii.low_utilization_stations||[]).map((s,i)=>`
    <div class="il-item">
      <div class="il-rank">${i+1}</div>
      <div style="flex:1"><div class="il-label">${s.city}</div><div class="il-sub">Underutilized</div></div>
      <span class="il-val" style="color:var(--c1)">${(s.avg_utilization||0).toFixed(1)}%</span>
    </div>`).join('');
}

async function updateMap(data, payload) {
  if (!mapInstance) return;
  const stations = data.recommended_stations||[];
  // Plot top 3 recommended stations on the map
  plotStations(stations);
  const orig = payload?.current_location||'Chennai';
  const dest = payload?.destination||'Madurai';
  const cp   = data.charging_plan;
  const routeInfo = await plotRoute(orig, dest, cp?.required ? cp.optimal_stop_city : null);
  // Update map route info panel
  const infoEl = document.getElementById('mapRouteInfo');
  if (infoEl && data.route_summary) {
    infoEl.style.display = 'block';
    infoEl.textContent = `${orig} → ${dest} · ${data.route_summary.distance} · ${data.route_summary.estimated_time}`;
  }
  // Show count
  const cntEl = document.getElementById('mapStationCount');
  if (cntEl) cntEl.textContent = stations.length + ' shown (run Load All TN for full coverage)';
}

// ─── ANALYTICS ──────────────────────────────────────────────────
async function loadAnalytics() {
  try {
    const [hourly, cities] = await Promise.all([
      fetch('http://localhost:5000/api/analytics/hourly').then(r=>r.json()),
      fetch('http://localhost:5000/api/analytics/cities').then(r=>r.json()),
    ]);
    renderHourlyChart(hourly);
    renderCityChart(cities);
  } catch {
    const hours = Array.from({length:24},(_,h) => ({
      hour:h,
      avg_vehicles: Math.round(4+8*Math.max(0,Math.sin((h-9)*Math.PI/13))+Math.random()*2),
      avg_demand: parseFloat((0.2+0.6*Math.max(0,Math.sin((h-9)*Math.PI/13))).toFixed(3)),
    }));
    renderHourlyChart(hours);
    renderCityChart(CITIES.map(c => ({
      city:c,
      avg_utilization:0.35+Math.random()*0.45,
      avg_rating:2.5+Math.random()*2,
      avg_wait:15+Math.random()*30,
    })));
  }
}

// ─── HELPERS ────────────────────────────────────────────────────
function setHtml(id, html) { const el=document.getElementById(id); if(el) el.innerHTML=html; }
function setStyle(id, s)   { const el=document.getElementById(id); if(el) el.style.cssText=s; }

// ─── INIT MAP ────────────────────────────────────────────────────
mapInstance = initMap('leafletMap');