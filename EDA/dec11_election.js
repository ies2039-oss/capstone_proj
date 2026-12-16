const electionData=JSON.parse(get("election-data").textContent);
const electionMonths=["May","June","July","August","September","October","November"];
const electionColors=["#245c95","#8054a5","#ba367c"];
function electionView(){
 const unit=get("trend-unit").value;
 get("election-unit").value=unit;
 const data=electionData[unit],noun=unit==="combined"?"records":unit;
 for(const key of ["volume","restrictive","open","hostility"])
  get("election-"+key).style.cssText="width:100%;max-width:"+
   (["volume","hostility"].includes(key)?"780px":"100%")+";margin:0 auto";
 const base={height:410,margin:{l:85,r:25,t:50,b:60},
  xaxis:{type:"category",categoryorder:"array",categoryarray:electionMonths,
   tickvals:electionMonths,title:{text:"Month (November = election month)"},fixedrange:true},
  yaxis:{rangemode:"tozero"},showlegend:true,hovermode:"x unified",
  legend:{orientation:"h",x:0,y:1.03,yanchor:"bottom",font:{size:chartType.legend},
   itemclick:false,itemdoubleclick:false}};
 const line=(cycle,i,key,dash="solid")=>({type:"scatter",mode:"lines+markers",
  name:String(cycle.year),legendgroup:String(cycle.year),x:electionMonths,
  y:cycle.months.map(r=>r[key]),line:{color:electionColors[i],width:2.5,dash},
  marker:{size:6},connectgaps:false});
 plot("election-volume",data.cycles.map((cycle,i)=>({...line(cycle,i,"n"),
  customdata:cycle.months.map(r=>[r.nx,r.ny]),
  hovertemplate:cycle.year+" · %{x}<br>Total: %{y:,} "+noun+
   "<br>Valid X: %{customdata[0]:,}<br>Valid Y: %{customdata[1]:,}<extra></extra>"})),
  {...base,
   yaxis:{title:{text:"Number of "+noun},rangemode:"tozero"}});
 const policyMax=Math.max(5,Math.ceil(Math.max(...data.cycles.flatMap(c=>
  c.months.flatMap(r=>[r.restrictivePct||0,r.openPct||0])))/5)*5);
 for(const [key,label,dash] of [["restrictive","Restrictive","solid"],["open","Open","dash"]]){
  plot("election-"+key,data.cycles.map((cycle,i)=>({...line(cycle,i,key+"Pct",dash),
   customdata:cycle.months.map(r=>[r[key],r.nx,r.n]),
   hovertemplate:cycle.year+" · "+label+" · %{x}<br>%{y:.2f}%"+
    "<br>"+label+": %{customdata[0]:,}<br>Valid X denominator: %{customdata[1]:,}"+
    "<br>Total "+noun+": %{customdata[2]:,}<extra></extra>"})),
   {...base,height:390,xaxis:{...base.xaxis},
    yaxis:{title:{text:"Share of valid X scores"},ticksuffix:"%",range:[0,policyMax]}});
 }
 plot("election-hostility",data.cycles.map((cycle,i)=>({...line(cycle,i,"hostilePct"),
  customdata:cycle.months.map(r=>[r.hostile,r.ny,r.n]),
  hovertemplate:cycle.year+" · %{x}<br>%{y:.2f}%"+
   "<br>Y≥2: %{customdata[0]:,}<br>Valid Y denominator: %{customdata[1]:,}"+
   "<br>Total "+noun+": %{customdata[2]:,}<extra></extra>"})),
  {...base,yaxis:{title:{text:"Share of valid Y scores"},ticksuffix:"%",rangemode:"tozero"}});
 for(const key of ["volume","policy","hostility"])
  get("election-"+key+"-note").textContent=data.takeaways[key];
}
get("election-unit").addEventListener("change",()=>{
 get("trend-unit").value=get("election-unit").value;
 get("trend-unit").dispatchEvent(new Event("change"));
});
window.addEventListener("record-unit-change",electionView);
electionView();
