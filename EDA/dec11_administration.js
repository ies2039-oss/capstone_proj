function administrationView(){
 const conditional=get("admin-mode").value==="nonzero";
 const base=metricData(),noun=metricNoun();
 const regimes=conditional?base.regimesNonzero:base.regimes;
 const distances=conditional?base.wassersteinNonzero:base.wasserstein;
 const minimum=Math.min(...regimes.map(r=>r.n));
 const maximum=Math.max(...regimes.map(r=>r.n));
 get("admin-mode-note").textContent=conditional?
  "Both axes nonzero: "+fmt(minimum)+"–"+fmt(maximum)+" "+noun+
  " per window. Table, heatmaps, and W₁ use this subset. Summaries are suppressed below n=100. Quarterly charts above are unchanged.":
  "Full view: the table uses available scores on each axis; heatmaps and W₁ use complete X/Y pairs, including zeros. Quarterly charts above are unchanged.";
 const number=(v,digits=3)=>v==null?"—":v.toFixed(digits);
 const header=["Administration",noun,"Retained share","Valid X","Valid Y","Both axes","Sarle’s b","Mean Y","Y≥2"];
 get("metric-table").innerHTML="<table><thead><tr>"+
  header.map(t=>"<th>"+t+"</th>").join("")+"</tr></thead><tbody>"+
  regimes.map((r,i)=>"<tr>"+[r.name,fmt(r.n),pct(r.n,base.regimes[i].n).toFixed(1)+"%",
   fmt(r.nx),fmt(r.ny),fmt(r.joint),number(r.b),number(r.meanY),number(r.extreme,2)+"%"]
   .map(t=>"<td>"+t+"</td>").join("")+"</tr>").join("")+"</tbody></table>";
 get("regime-heatmaps").replaceChildren();
 const maxCell=Math.max(...regimes.flatMap(r=>r.hist.flat().map(k=>pct(k,r.joint)||0)));
 const upper=conditional?Math.max(5,Math.ceil(maxCell/5)*5):100;
 regimes.forEach((r,i)=>{
  const panel=document.createElement("div");panel.className="panel";
  panel.innerHTML="<h3>"+r.name+"</h3><div id='regime-"+i+"' class='plot'></div><p class='note'>"+
   (conditional?"Both axes nonzero":"Complete pairs")+" n="+fmt(r.joint)+
   "; "+pct(r.joint,base.regimes[i].n).toFixed(1)+"% of all "+noun+" in this window. "+
   (conditional?"Zero row and column excluded. ":"Includes zero scores. ")+
   "All four panels share the same 0–"+upper+"% color scale.</p>";
  get("regime-heatmaps").append(panel);
  plot("regime-"+i,[{type:"heatmap",x:d.scoreValues,y:d.scoreValues,
   z:r.hist.map((row,y)=>row.map((k,x)=>conditional&&(x===3||y===3)?null:pct(k,r.joint))),
   customdata:r.hist,zmin:0,zmax:upper,hoverongaps:false,
   colorscale:[[0,"#f5f6fb"],[.1,"#c4daee"],[.35,"#8e94ce"],[.65,"#9864ae"],[1,"#8b246e"]],colorbar:{ticksuffix:"%",thickness:10},
   hovertemplate:"X %{x} · Y %{y}<br>%{z:.2f}% (%{customdata:,} "+noun+")<extra></extra>"}],
   {height:330,xaxis:{dtick:1,title:{text:"Policy X",font:{color:xColors[1]}}},
    yaxis:{dtick:1,title:{text:"Expression Y",font:{color:yColors[5]}}}});
 });
 const names=["Obama<br>2015–2017 data","Trump I<br>2017–2021","Biden<br>2021–2025","Trump II<br>2025 data"];
 plot("wasserstein-plot",[{type:"heatmap",x:names,y:names,z:distances,
  text:distances.map(row=>row.map(v=>v.toFixed(3))),texttemplate:"%{text}",
  zmin:0,colorscale:[[0,"#f5f6fb"],[.1,"#c4daee"],[.35,"#8e94ce"],[.65,"#9864ae"],[1,"#8b246e"]],colorbar:{title:{text:"W₁"}},
  hovertemplate:"%{y} → %{x}<br>W₁=%{z:.4f} score units<extra></extra>"}],
  {height:400,margin:{l:150,r:60,t:20,b:110},xaxis:{tickangle:-20},yaxis:{autorange:"reversed"}});
 const pairs=[];
 for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)pairs.push([distances[i][j],i,j]);
 pairs.sort((a,b)=>a[0]-b[0]);
 get("wasserstein-summary").textContent=[pairs.at(-1),pairs[0]].map(([v,i,j],k)=>
  regimes[i].name.split(":")[0]+" vs. "+regimes[j].name.split(":")[0]+": W₁="+
  v.toFixed(3)+" ("+(k===0?"most":"least")+" different in this view)").join(". ")+". "+
  (conditional?"Filtering zeros changes the population; these distances are conditional comparisons. ":"")+
  "W₁ retains the existing Euclidean cost on the ordinal score grid.";
}
get("admin-mode").addEventListener("change",administrationView);
