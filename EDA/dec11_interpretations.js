// Findings use the same aggregates and denominators as their charts.
const findingPercent=(k,n)=>n?(100*k/n).toFixed(1)+"%":"unavailable";
const findingNumber=(n,digits=3)=>n==null?"unavailable":n.toFixed(digits);
function finding(id,anchor,html){
 let node=get(id);
 if(!node){
  node=document.createElement("div");node.id=id;node.className="interpretation";
  get(anchor).insertAdjacentElement("afterend",node);
 }
 node.innerHTML="<strong>Key findings</strong>"+html;
}
function findingsScores(){
 const nonzero=get("score-zero-mode").value==="nonzero";
 const r=d.scopes[get("scope").value].groups.all;
 const x=r.policy,y=r.expression,nx=sum(x)-(nonzero?x[3]:0);
 const ny=sum(y)-(nonzero?y[3]:0),restrict=sum(x.slice(0,3)),open=sum(x.slice(4));
 const hostile=sum(y.slice(4)),respect=sum(y.slice(0,3));
 finding("policy-findings","policy-note","<p>Restrictive positions account for <b>"+
  findingPercent(restrict,nx)+"</b> and open positions for <b>"+
  findingPercent(open,nx)+"</b> of "+(nonzero?"nonzero":"available")+
  " policy scores. "+(nonzero?"Among directional scores, −2 accounts for "+
   findingPercent(x[1],nx)+". Across all available X scores, "+findingPercent(x[3],sum(x))+" have no clear direction.":"Zero scores account for "+
   findingPercent(x[3],nx)+"; Qwen identified no clear policy direction in these records.")+
  "</p><p>"+(restrict>open?"Restrictive positions are more common than open positions":
   "Open positions are at least as common as restrictive positions")+
  " in this selected sample. Zero is excluded independently for each axis in the marginal charts.</p>");
 const post=d.scopes.posts.groups.all,comment=d.scopes.comments.groups.all;
 finding("expression-findings","expression-note","<p>"+(nonzero?
  "Among nonzero expression scores, <b>"+findingPercent(hostile,ny)+
  " express hostility</b> and "+findingPercent(respect,ny)+
  " express explicit respect. Across all available Y scores, "+findingPercent(y[3],sum(y))+" have no qualifying respect or hostility.":
  "Strong hostility (Y≥2) accounts for <b>"+findingPercent(sum(y.slice(5)),ny)+
  "</b> of available expression scores; explicit respect accounts for "+
  findingPercent(respect,ny)+". Zero scores account for "+findingPercent(y[3],ny)+".")+
  "</p><p>Across all available Y scores, strong hostility is more common in comments ("+
  findingPercent(sum(comment.expression.slice(5)),sum(comment.expression))+
  ") than posts ("+findingPercent(sum(post.expression.slice(5)),sum(post.expression))+
  "). This points to a difference between conversational replies and original posts. "+
  "Concentrations at −2 and +2 motivate closer review of score calibration.</p>");
 const nzN=sum(r.joint.flatMap((row,yi)=>row.filter((_,xi)=>yi!==3&&xi!==3)));
 const denominator=nonzero?nzN:r.jointN;
 const jointConcentration=row=>{
  const n=sum(row.joint.flatMap((line,yi)=>line.filter((_,xi)=>yi!==3&&xi!==3)));
  return findingPercent(row.joint[5][1],n);
 };
 finding("joint-findings","joint-note","<p>"+(nonzero?
  "<b>(−2, +2) accounts for "+findingPercent(r.joint[5][1],denominator)+
  "</b> of records with nonzero scores on both axes; (−3, +2) adds "+
  findingPercent(r.joint[5][0],denominator)+". Restrictive policy positions and hostile expression dominate this subset.":
  "<b>(0, 0) accounts for "+findingPercent(r.joint[3][3],denominator)+
  "</b> of complete pairs and "+findingPercent(r.joint[3][3],r.n)+
  " of all records in the selected sample. Many records have neither a directional policy score nor a qualifying expression score.")+
  "</p><p>"+(nonzero?"Across the full record types, this cell represents "+
  jointConcentration(comment)+" of comments and "+jointConcentration(post)+
  " of posts with both scores nonzero. ":"")+
  "Exploratory review identified challenges with quotation attribution, sarcasm, context, targets, and adjacent score levels. Their prevalence in the corpus remains unmeasured.</p>");
}
function findingsTrends(){
 const unit=get("trend-unit").value,base=m.byUnit[unit],q=base.quarters;
 const noun=unit==="combined"?"records":unit;
 const broad=r=>100*sum(r.xCounts.slice(0,2))/r.nx;
 const valid=q.filter(r=>r.nx>0),peakPolicy=valid.reduce((a,b)=>broad(a)>=broad(b)?a:b);
 const lowPolicy=valid.reduce((a,b)=>broad(a)<=broad(b)?a:b),last=q.at(-1);
 finding("trend-findings","policy-trend","<p>Broad restriction (X=−3 or −2) reaches <b>"+
  broad(peakPolicy).toFixed(1)+"% in "+peakPolicy.period+"</b>, falls as low as "+
  broad(lowPolicy).toFixed(1)+"% in "+lowPolicy.period+", and ends at "+
  broad(last).toFixed(1)+"% in "+last.period+" for "+noun+
  ". The pattern fluctuates rather than increasing steadily.</p>");
 const peak=q.reduce((a,b)=>a.n>=b.n?a:b);
 finding("volume-findings","post-counts","<p>Discussion volume peaks at <b>"+
  fmt(peak.n)+" "+noun+" in "+peak.period+"</b>. "+(unit==="combined"?
  "The sharp rise in late 2024 and 2025 is largely driven by comments. ":"")+
  "These counts describe activity in the retained corpus, not the prevalence of immigrant-labor discussion across Reddit.</p>");
}
function findingsMetrics(){
 const base=metricData(),q=base.quarters,noun=metricNoun();
 const a=q.find(r=>r.period==="2025 Q2"),b=q.find(r=>r.period==="2025 Q3");
 const peak=q.filter(r=>r.b!=null).reduce((a,b)=>a.b>=b.b?a:b);
 finding("b-findings","bimodality-plot","<p>For "+noun+", Sarle’s coefficient changes from <b>"+
  findingNumber(a.b)+" in 2025 Q2 to "+findingNumber(b.b)+" in Q3</b>. "+
  "The highest reportable value is "+findingNumber(peak.b)+" in "+peak.period+
  ". Read this alongside the policy distribution: skew and a large zero-score group also affect b.</p>");
 const comparable=m.byUnit.comments.quarters.map((c,i)=>[c,m.byUnit.posts.quarters[i]])
  .filter(([c,p])=>c.meanY!=null&&p.meanY!=null);
 const higher=comparable.filter(([c,p])=>c.meanY>p.meanY).length;
 finding("mean-findings","mean-y-plot","<p>Mean expression for "+noun+" changes from <b>"+
  findingNumber(a.meanY)+" in 2025 Q2 to "+findingNumber(b.meanY)+" in Q3</b>. "+
  "Comments have a higher mean than posts in "+higher+" of "+comparable.length+
  " quarters with reportable means for both. Hostile expression fluctuates across quarters; its pattern can differ from policy direction.</p>");
 finding("hostility-findings","extreme-plot","<p>Strong hostility among "+noun+
  " changes from <b>"+findingNumber(a.extreme,1)+"% in 2025 Q2 to "+
  findingNumber(b.extreme,1)+"% in Q3</b>. The share uses all available Y scores, including zero. "+
  (b.b>a.b&&b.extreme<a.extreme?"Policy bimodality rises over the same interval: the two measures move in opposite directions.":
  "The hostility series and policy bimodality follow different paths; neither should stand in for the other.")+"</p>");
 findingsAdministration();
}
function findingsAdministration(){
 const conditional=get("admin-mode").value==="nonzero",base=metricData();
 const regimes=conditional?base.regimesNonzero:base.regimes,noun=metricNoun();
 const t=regimes[1],b=regimes[2];
 const restrict=r=>findingPercent(sum(r.xCounts.slice(0,3)),r.nx);
 const bs=regimes.filter(r=>r.b!=null).map(r=>r.b);
 finding("admin-findings","metric-table","<p>For "+noun+", restrictive positions account for <b>"+
  restrict(t)+" under Trump I and "+restrict(b)+" under Biden</b> in this view. "+
  (conditional?"These records have nonzero scores on both axes.":
   "The share with no expressed policy direction rises from "+findingPercent(t.xCounts[3],t.nx)+
   " to "+findingPercent(b.xCounts[3],b.nx)+".")+"</p><p>Sarle’s b ranges from "+
  findingNumber(Math.min(...bs))+" to "+findingNumber(Math.max(...bs))+
  ". The bar charts below show whether a large value reflects two opposing clusters or a skewed distribution.</p>");
 const shares=regimes.map(r=>pct(conditional?r.hist[5][1]:r.hist[3][3],r.joint));
 finding("admin-heatmap-findings","regime-heatmaps","<p>"+(conditional?
  "The (−2, +2) cell accounts for <b>"+Math.min(...shares).toFixed(1)+"%–"+
  Math.max(...shares).toFixed(1)+"%</b> of jointly nonzero "+noun+
  " across administrations. This concentration of restrictive policy positions and hostility persists across the four windows.":
  "Both-zero records account for <b>"+regimes.map(r=>findingPercent(r.hist[3][3],r.joint)).join(", ")+
  "</b> of complete pairs, from Obama through Trump II. These percentages exclude records with either score null.")+"</p>");
 const closest=matrix=>{
  const pairs=[];
  for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)pairs.push({v:matrix[i][j],i,j});
  pairs.sort((a,b)=>a.v-b.v);return {near:pairs[0],far:pairs.at(-1)};
 };
 const full=closest(base.wasserstein),nz=closest(base.wassersteinNonzero);
 const pair=r=>base.regimes[r.i].name.split(":")[0]+" and "+base.regimes[r.j].name.split(":")[0];
 finding("distance-findings","wasserstein-summary","<p>Including zeros, <b>"+pair(full.far)+
  " differ most (W₁="+findingNumber(full.far.v)+")</b>, while "+pair(full.near)+
  " are closest ("+findingNumber(full.near.v)+"). Among jointly nonzero records, the closest pair is <b>"+
  pair(nz.near)+" ("+findingNumber(nz.near.v)+")</b>. Removing the zero-score group changes which administrations look most similar.</p>");
}
function findingsCommunity(){
 const unit=get("trend-unit").value,context=d.communityByUnit[unit];
 const topic=get("community-mode").value==="topic";
 const index=d.periods.indexOf("2025 Q3"),previous=index-1;
 const ranked=Object.entries(context.communities).map(([sub,rows])=>{
  const value=i=>pct(topic?rows[i][1]:rows[i][0],topic?rows[i][0]:context.periods[i].n);
  return {sub,before:value(previous),after:value(index)};
 }).filter(r=>r.before!=null&&r.after!=null).sort((a,b)=>b.after-a.after);
 const top=ranked[0];
 finding("community-findings","community-note","<p>Among the eight displayed communities, <b>r/"+
  top.sub+"</b> has the highest "+(topic?"H‑1B mention rate":"corpus share")+
  " in 2025 Q3: "+top.after.toFixed(1)+"%, compared with "+top.before.toFixed(1)+
  "% in Q2. "+(topic?"Variation across communities shows how topic focus differs.":
  "Changes in participating communities may contribute to shifts in overall score distributions.")+"</p>");
}
function findingsElections(){
 const notes=electionData[get("trend-unit").value].takeaways;
 for(const key of ["volume","policy","hostility"])
  get("election-"+key+"-note").textContent=notes[key];
}
function updateFindings(){
 findingsScores();findingsTrends();findingsMetrics();findingsCommunity();findingsElections();
}
document.addEventListener("change",event=>{
 if(event.target.matches("select"))updateFindings();
});
window.addEventListener("record-unit-change",updateFindings);
requestAnimationFrame(()=>get("bimodality-plot").on("plotly_click",updateFindings));
updateFindings();
