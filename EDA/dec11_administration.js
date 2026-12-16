function administrationView(){
 get("admin-unit").value=get("metrics-unit").value;
 const conditional=get("admin-mode").value==="nonzero";
 const base=metricData(),noun=metricNoun();
 const regimes=conditional?base.regimesNonzero:base.regimes;
 const minimum=Math.min(...regimes.map(r=>r.n));
 const maximum=Math.max(...regimes.map(r=>r.n));
 get("admin-mode-note").textContent=conditional?
  "Both axes nonzero: "+fmt(minimum)+"–"+fmt(maximum)+" "+noun+
  " per window. Table and distribution plots use this subset. W₁ shows both score views. Summaries are suppressed below n=100. Quarterly charts above are unchanged.":
  "Full view: the table uses available scores on each axis; heatmaps and W₁ use complete X/Y pairs, including zeros. Quarterly charts above are unchanged.";
 const number=(v,digits=3)=>v==null?"—":v.toFixed(digits);
 const header=["Administration",noun.charAt(0).toUpperCase()+noun.slice(1),"Sarle’s b","Mean Y","Y≥2",...(conditional?["Both scores nonzero (%)"]:[]),"Valid X","Valid Y","Both axes"];
 get("metric-table").innerHTML="<table><thead><tr>"+
  header.map((t,i)=>'<th data-column-help="'+i+'" tabindex="0" style="cursor:default">'+t+"</th>").join("")+"</tr></thead><tbody>"+
  regimes.map((r,i)=>"<tr>"+[r.name,fmt(r.n),number(r.b),number(r.meanY),number(r.extreme,2)+"%",
   ...(conditional?[pct(r.n,base.regimes[i].n).toFixed(1)+"%"]:[]),fmt(r.nx),fmt(r.ny),fmt(r.joint)]
   .map(t=>"<td>"+t+"</td>").join("")+"</tr>").join("")+"</tbody></table>";
 const columnHelp=[
  "Administration period covered by the data. Obama covers 2015 onward; Trump II covers 2025 only.",
  "Number of selected "+noun+" in this period. "+(conditional?
   "Only records with both X and Y nonzero and non-null are included.":"Includes records with zero or null scores."),
  "Shape of the policy X distribution for this period, calculated from its valid X scores. A larger b can reflect two peaks or strong skew; it does not by itself establish polarization. Hidden below 100 scores or with no variation.",
  "Average of available Y scores in the selected records. Positive values indicate more hostility; negative values indicate more explicit respect. Hidden below 100 valid Y scores.",
  "Records with Y≥2 ÷ selected records with a non-null Y score × 100%. Measures strong hostility, including direct insults, degrading group claims, exclusion, or more extreme expression.",
  ...(conditional?["Records with both X and Y nonzero and non-null ÷ all "+noun+" in this administration period × 100%."]:[]),
  "Number of selected records with a non-null policy X score. This is the denominator for policy shares and the sample used for Sarle’s b.",
  "Number of selected records with a non-null expression Y score. This is the denominator for Mean Y and Y≥2.",
  "Number of selected records with both X and Y non-null. These complete pairs enter the administration 2D distribution."
 ];
 let tooltip=document.getElementById("admin-column-tooltip");
 if(!tooltip){
  tooltip=document.createElement("div");tooltip.id="admin-column-tooltip";
  tooltip.setAttribute("role","tooltip");
  tooltip.style.cssText="position:fixed;z-index:10000;max-width:320px;padding:10px 12px;background:#26332d;color:white;border-radius:6px;font:var(--weight-body) var(--font-caption)/var(--line-caption) var(--font);pointer-events:none;display:none";
  document.body.append(tooltip);
  const hide=()=>{tooltip.style.display="none";};
  window.addEventListener("scroll",hide,true);window.addEventListener("resize",hide);
 }
 tooltip.style.display="none";
 get("metric-table").querySelectorAll("[data-column-help]").forEach(header=>{
  header.setAttribute("aria-describedby",tooltip.id);
  const show=()=>{
   tooltip.textContent=columnHelp[Number(header.dataset.columnHelp)];
   tooltip.style.display="block";
   const r=header.getBoundingClientRect(),box=tooltip.getBoundingClientRect();
   tooltip.style.left=Math.max(8,Math.min(r.left,window.innerWidth-box.width-8))+"px";
   tooltip.style.top=(r.bottom+box.height+16>window.innerHeight?
    Math.max(8,r.top-box.height-8):r.bottom+8)+"px";
  };
  const hide=()=>{tooltip.style.display="none";};
  header.addEventListener("mouseenter",show);header.addEventListener("mouseleave",hide);
  header.addEventListener("focus",show);header.addEventListener("blur",hide);
 });
 get("admin-policy-distributions").replaceChildren();
 const policyUpper=Math.max(10,Math.ceil(Math.max(...regimes.flatMap(r=>
  r.xCounts.map(n=>pct(n,r.nx)||0)))/10)*10);
 regimes.forEach((r,i)=>{
  const panel=document.createElement("div");panel.className="panel";
  panel.innerHTML="<h3>"+r.name+"</h3><p class='note'>Sarle’s b = "+
   (r.b==null?"not reported":r.b.toFixed(3))+" · n = "+fmt(r.nx)+
   "</p><div id='admin-policy-"+i+"' class='plot'></div>";
  get("admin-policy-distributions").append(panel);
  const indices=d.scoreValues.map((_,j)=>j).filter(j=>!conditional||j!==3);
  plot("admin-policy-"+i,[{type:"bar",x:indices.map(j=>d.scoreValues[j]),
   y:indices.map(j=>pct(r.xCounts[j],r.nx)),
   marker:{color:indices.map(j=>xColors[j])},
   text:indices.map(j=>r.xCounts[j]?pct(r.xCounts[j],r.nx).toFixed(1)+"%":""),
   textposition:"outside",cliponaxis:false,textfont:{size:chartType.cell},
   customdata:indices.map(j=>[r.xCounts[j],r.nx]),
   hovertemplate:"X=%{x}<br>%{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,} "+
    noun+")<extra></extra>"}],
   {height:310,showlegend:false,margin:{l:60,r:20,t:25,b:65},
    xaxis:{type:"category",categoryorder:"array",categoryarray:indices.map(j=>d.scoreValues[j]),
     title:{text:"Restrictive ← Policy X → Open",font:{color:xColors[1]}}},
    yaxis:{title:{text:"Share of valid X scores"},ticksuffix:"%",range:[0,policyUpper*1.12]}});
 });
 get("regime-heatmaps").replaceChildren();
 const maxCell=Math.max(...regimes.flatMap(r=>r.hist.flat().map(k=>pct(k,r.joint)||0)));
 const upper=conditional?Math.max(5,Math.ceil(maxCell/5)*5):100;
 regimes.forEach((r,i)=>{
  const panel=document.createElement("div");panel.className="panel";
  panel.innerHTML="<h3>"+r.name+" (n = "+fmt(r.joint)+")</h3>"+
   "<div id='regime-"+i+"' class='plot'></div>";
  get("regime-heatmaps").append(panel);
  const topCells=r.hist.flatMap((row,y)=>row.map((n,x)=>({n,x,y})))
   .filter(c=>c.n>0&&(!conditional||(c.x!==3&&c.y!==3)))
   .sort((a,b)=>b.n-a.n||a.y-b.y||a.x-b.x).slice(0,10);
  const labels=topCells.map(c=>({x:d.scoreValues[c.x],y:d.scoreValues[c.y],
   xref:"x",yref:"y",showarrow:false,
   text:(pct(c.n,r.joint)<.1?"<0.1":pct(c.n,r.joint).toFixed(1))+"%",
   font:{size:chartType.caption,color:pct(c.n,r.joint)/upper>.5?"#fff":"#26332d"}}));
  plot("regime-"+i,[{type:"heatmap",x:d.scoreValues,y:d.scoreValues,
   z:r.hist.map((row,y)=>row.map((k,x)=>conditional&&(x===3||y===3)?null:pct(k,r.joint))),
   customdata:r.hist,zmin:0,zmax:upper,hoverongaps:false,
   colorscale:[[0,"#f5f6fb"],[.1,"#c4daee"],[.35,"#8e94ce"],[.65,"#9864ae"],[1,"#8b246e"]],colorbar:{ticksuffix:"%",thickness:10},
   hovertemplate:"X %{x} · Y %{y}<br>%{z:.2f}% (%{customdata:,} "+noun+")<extra></extra>"}],
   {height:330,annotations:labels,xaxis:{dtick:1,title:{text:"Policy X",font:{color:xColors[1]}}},
    yaxis:{dtick:1,title:{text:"Expression Y",font:{color:yColors[5]}}}});
 });
 const names=["Obama<br>2015–2017 data","Trump I<br>2017–2021","Biden<br>2021–2025","Trump II<br>2025 data"];
 const distances=base.wasserstein.map((row,i)=>row.map((v,j)=>
  i===j?null:i<j?v:base.wassersteinNonzero[i][j]));
 const views=distances.map((row,i)=>row.map((_,j)=>
  i<j?"Including zero scores":"Both scores nonzero"));
 const colorMax=Math.max(...distances.flat().filter(v=>v!=null));
 get("wasserstein-plot").style.cssText="width:100%;max-width:780px;margin:0 auto";
 plot("wasserstein-plot",[{type:"heatmap",x:names,y:names,z:distances,
  text:distances.map(row=>row.map(v=>v==null?"":v.toFixed(3))),texttemplate:"%{text}",
  customdata:views,hoverongaps:false,xgap:2,ygap:2,
  zmin:0,zmax:colorMax,
  colorscale:[[0,"#f5f6fb"],[.1,"#c4daee"],[.35,"#8e94ce"],[.65,"#9864ae"],[1,"#8b246e"]],
  colorbar:{title:{text:"W₁"}},
  hovertemplate:"%{y} vs. %{x}<br>%{customdata}<br>W₁=%{z:.4f} score units<extra></extra>"}],
  {height:400,margin:{l:115,r:55,t:20,b:100},xaxis:{tickangle:-20},yaxis:{autorange:"reversed"}});
 get("wasserstein-summary").textContent="";

}
get("admin-mode").addEventListener("change",administrationView);

get("admin-unit").addEventListener("change",()=>{
 get("metrics-unit").value=get("admin-unit").value;
 get("metrics-unit").dispatchEvent(new Event("change"));
});

for(const id of ["admin-policy-details","admin-joint-details"]){
 get(id).addEventListener("toggle",()=>{
  if(!get(id).open)return;
  requestAnimationFrame(()=>{
   administrationView();
   if(typeof findingsAdministration==="function")findingsAdministration();
  });
 });
}
