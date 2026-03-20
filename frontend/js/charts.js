let hourlyChart=null, cityChart=null, demandGauge=null;
function destroyChart(r){if(r){try{r.destroy();}catch(e){}}}

function renderHourlyChart(data){
  const ctx=document.getElementById('hourlyChart'); if(!ctx)return;
  destroyChart(hourlyChart);
  hourlyChart=new Chart(ctx,{
    type:'bar',
    data:{
      labels:data.map(d=>`${d.hour}:00`),
      datasets:[
        {label:'Avg Vehicles',data:data.map(d=>parseFloat(d.avg_vehicles||0).toFixed(1)),
         backgroundColor:'rgba(79,168,232,0.25)',borderColor:'rgba(79,168,232,0.8)',
         borderWidth:1,borderRadius:5,yAxisID:'y'},
        {label:'Demand Index %',data:data.map(d=>(parseFloat(d.avg_demand||0)*100).toFixed(1)),
         type:'line',borderColor:'#6366F1',backgroundColor:'rgba(99,102,241,0.1)',
         borderWidth:2.5,pointRadius:3,fill:true,tension:0.4,yAxisID:'y1'}
      ]
    },
    options:{
      responsive:true,maintainAspectRatio:false,
      interaction:{mode:'index',intersect:false},
      plugins:{
        legend:{labels:{color:'#475569',font:{size:12}}},
        tooltip:{backgroundColor:'rgba(255,255,255,0.95)',borderColor:'rgba(219,234,254,0.9)',
          borderWidth:1,titleColor:'#0F172A',bodyColor:'#475569',
          boxShadow:'0 4px 16px rgba(79,168,232,0.12)'}
      },
      scales:{
        x:{ticks:{color:'#94A3B8',font:{size:11}},grid:{color:'rgba(219,234,254,0.5)'}},
        y:{ticks:{color:'#94A3B8',font:{size:11}},grid:{color:'rgba(219,234,254,0.5)'},position:'left'},
        y1:{ticks:{color:'#6366F1',font:{size:11},callback:v=>v+'%'},grid:{display:false},position:'right'}
      }
    }
  });
}

function renderCityChart(data){
  const ctx=document.getElementById('cityChart'); if(!ctx)return;
  destroyChart(cityChart);
  const colors=['rgba(79,168,232,0.75)','rgba(45,212,191,0.75)','rgba(99,102,241,0.75)','rgba(245,158,11,0.75)',
                'rgba(249,115,22,0.75)','rgba(16,185,129,0.75)','rgba(139,92,246,0.75)',
                'rgba(236,72,153,0.75)','rgba(20,184,166,0.75)','rgba(251,146,60,0.75)'];
  const util=data.map(d=>typeof d.avg_utilization==='number'?parseFloat((d.avg_utilization*100).toFixed(1)):parseFloat(d.avg_utilization||50));
  cityChart=new Chart(ctx,{
    type:'bar',
    data:{labels:data.map(d=>d.city||'—'),datasets:[{label:'Utilization %',data:util,backgroundColor:colors,borderRadius:6}]},
    options:{
      responsive:true,maintainAspectRatio:false,
      plugins:{legend:{display:false},tooltip:{backgroundColor:'rgba(255,255,255,0.95)',borderColor:'rgba(219,234,254,0.9)',borderWidth:1,titleColor:'#0F172A',bodyColor:'#475569'}},
      scales:{
        x:{ticks:{color:'#94A3B8',font:{size:11}},grid:{display:false}},
        y:{ticks:{color:'#94A3B8',font:{size:11},callback:v=>v+'%'},grid:{color:'rgba(219,234,254,0.5)'}}
      }
    }
  });
}

function renderDemandDonut(canvas, demand_index){
  destroyChart(demandGauge);
  const pct=Math.round(demand_index*100);
  const rem=100-pct;
  const color=pct<40?'#2DD4BF':pct<70?'#F59E0B':'#F97316';
  demandGauge=new Chart(canvas,{
    type:'doughnut',
    data:{datasets:[{data:[pct,rem],
      backgroundColor:[color,'rgba(219,234,254,0.5)'],
      borderWidth:0, circumference:270, rotation:-135}]},
    options:{cutout:'74%',responsive:false,plugins:{legend:{display:false},tooltip:{enabled:false}}}
  });
  return {pct, color};
}

export {renderHourlyChart, renderCityChart, renderDemandDonut};