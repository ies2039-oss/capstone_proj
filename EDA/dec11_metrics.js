const m=JSON.parse(document.getElementById("polarization-data").textContent);
function metricData(){return m.byUnit[get("metrics-unit").value];}
function metricNoun(){
 const unit=get("metrics-unit").value;
 return unit==="combined"?"records":unit;
}
function metricShading(){
 return get("metrics-unit").value==="posts"?{
  shapes:[{type:"rect",xref:"x",yref:"paper",x0:27.5,x1:31.5,y0:0,y1:1,
   fillcolor:"#e6ddc4",opacity:.3,line:{width:0},layer:"below"}],
  annotations:[{xref:"x",yref:"paper",x:29.5,y:1.07,showarrow:false,
   text:"2022: low post counts",font:{size:chartType.caption}}]
 }:{shapes:[],annotations:[]};
}
function metricLine(id,key,title,percent=false){
 const q=metricData().quarters;
 plot(id,[{type:"scatter",mode:"lines+markers",x:q.map(r=>r.period),y:q.map(r=>r[key]),
  connectgaps:false,line:{color:key==="b"?xColors[1]:yColors[5]},
  customdata:q.map(r=>key==="b"?r.nx:r.ny),
  hovertemplate:"%{x}<br>%{y:.3f}"+(percent?"%":"")+
   "<br>Scored n=%{customdata:,}<extra></extra>"}],
  {height:360,showlegend:false,xaxis:{type:"category",dtick:4,tickangle:-35},
   yaxis:{title:{text:title},ticksuffix:percent?"%":"",rangemode:"tozero"},
   ...metricShading()});
}
function quarterDistribution(){
 const r=metricData().quarters.find(q=>q.period===get("b-quarter").value);
 const hideZero=get("b-zero-view").value==="hide";
 get("b-quarter-summary").textContent="Sarle’s b = "+
  (r.b==null?"not reported (fewer than 100 scores or no variation)":r.b.toFixed(3));
 plot("b-quarter-plot",[{type:"bar",x:d.scoreValues,
  y:r.xCounts.map((n,i)=>hideZero&&i===3?null:pct(n,r.nx)),marker:{color:xColors},
  customdata:r.xCounts.map(n=>[n,r.nx]),
  hovertemplate:"X=%{x}<br>%{y:.1f}% (%{customdata[0]:,} / %{customdata[1]:,} "+
   metricNoun()+")<extra></extra>"}],
  {showlegend:false,xaxis:{dtick:1,title:{text:"Restrictive ← Policy X → Open"}},
   yaxis:{rangemode:"tozero",ticksuffix:"%",title:{text:"Share of scored "+metricNoun()}}});
}
function metricsView(){
 const noun=metricNoun(),base=metricData();
 get("metrics-title").textContent="Polarization metrics from scored "+noun+
  " (n = "+fmt(sum(base.quarters.map(r=>r.n)))+", 2015–2025)";
 metricLine("bimodality-plot","b","Sarle’s b");
 metricLine("mean-y-plot","meanY","Mean Y");
 metricLine("extreme-plot","extreme","Share Y≥2",true);
 quarterDistribution();
 administrationView();
}
get("b-quarter").replaceChildren(...m.quarters.map(r=>new Option(r.period,r.period)));
get("b-quarter").value="2025 Q1";
get("b-quarter").addEventListener("change",quarterDistribution);
get("b-zero-view").addEventListener("change",quarterDistribution);
get("metrics-unit").value=get("trend-unit").value;
get("metrics-unit").addEventListener("change",()=>{
 get("trend-unit").value=get("metrics-unit").value;
 postTrendView();
 window.dispatchEvent(new Event("record-unit-change"));
});
window.addEventListener("record-unit-change",()=>{
 get("metrics-unit").value=get("trend-unit").value;
 metricsView();
});
// Bind once after the first chart render.
requestAnimationFrame(()=>get("bimodality-plot").on("plotly_click",event=>{
 get("b-quarter").value=event.points[0].x;quarterDistribution();
}));
