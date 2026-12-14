function communitySection(){
 const unit=get("trend-unit").value;
 const noun=unit==="combined"?"records":unit;
 const context=d.communityByUnit[unit];
 const topic=get("community-mode").value==="topic";
 const communities=Object.entries(context.communities);
 const cells=communities.map(([,values])=>values.map(([n,hits],i)=>
  topic?[hits,n]:[n,context.periods[i].n]));
 const z=cells.map(row=>row.map(([k,n])=>pct(k,n)));
 get("community-title").textContent="Eight subreddits with the most retained "+noun;
 get("community-summary").textContent="Uses the same record type as the trend and metrics selectors: "+
  (unit==="combined"?"posts and comments":unit)+". Shows topic frequency and community composition.";
 plot("community-plot",[{type:"heatmap",x:d.periods,
  y:communities.map(([name])=>"r/"+name),z,customdata:cells,
  zmin:0,zmax:topic?100:Math.max(1,...z.flat().filter(v=>v!=null)),
  colorscale:[[0,"#f5f6fb"],[.1,"#c4daee"],[.35,"#8e94ce"],[.65,"#9864ae"],[1,"#8b246e"]],xgap:1,ygap:1,hoverongaps:false,
  colorbar:{ticksuffix:"%",thickness:12},
  hovertemplate:"%{y} · %{x}<br>%{z:.1f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>"}],
  {height:353,margin:{l:116,r:55,b:63},xaxis:{type:"category",tickangle:-35},
   yaxis:{autorange:"reversed"}});
 get("community-note").textContent=topic?
  "H‑1B mentions in the focal text / retained "+noun+" in the same subreddit and quarter.":
  "Subreddit’s retained "+noun+" / all retained "+noun+" that quarter.";
}
get("community-mode").addEventListener("change",communitySection);
window.addEventListener("record-unit-change",communitySection);
communitySection();
