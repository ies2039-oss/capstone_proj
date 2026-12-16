const chartStyles=getComputedStyle(document.documentElement);
const chartType=Object.fromEntries(["axis","tick","cell","legend","caption"].map(role=>
 [role,parseFloat(chartStyles.getPropertyValue("--font-chart-"+role))]));
function chartTypography(traces,layout){
 const family=chartStyles.getPropertyValue("--font").trim();
 const font=(original,size,weight=400)=>({...original,family,size,weight});
 const title=value=>{const t=typeof value==="string"?{text:value}:(value||{});
  return {...t,font:font(t.font,chartType.axis,500)};};
 layout.font=font(layout.font,chartType.tick);
 layout.hoverlabel={...layout.hoverlabel,font:font(layout.hoverlabel?.font,chartType.legend)};
 layout.legend={...layout.legend,font:font(layout.legend?.font,chartType.legend),
  title:{...layout.legend?.title,font:font(layout.legend?.title?.font,chartType.axis,500)}};
 for(const [key,axis] of Object.entries(layout)){
  if(!/^[xy]axis\d*$/.test(key))continue;
  layout[key]={...axis,automargin:true,tickfont:font(axis.tickfont,chartType.tick),title:{...title(axis.title),standoff:axis.title?.standoff??12}};
 }
 layout.annotations=layout.annotations?.map(a=>({...a,font:font(a.font,chartType.caption)}));
 layout.margin={l:Math.max(70,layout.margin.l),r:Math.max(35,layout.margin.r),
  t:Math.max(35,layout.margin.t),b:Math.max(75,layout.margin.b)};
 const width=layout.width-layout.margin.l-layout.margin.r;
 const bottomLegend=layout.showlegend!==false&&(layout.legend.y??0)<0;
 const entry=layout.legend.entrywidthmode==="fraction"?
  width*layout.legend.entrywidth:width/Math.min(3,traces.length);
 const limit=Math.max(14,Math.floor(entry/(chartType.legend*.55)));
 const wrap=text=>String(text).split(/<br\s*\/?>(?:\s*)/).flatMap(line=>{
  const lines=[""];
  for(const word of line.split(" ")){
   const i=lines.length-1;
   if(lines[i]&&(lines[i]+" "+word).length>limit)lines.push(word);
   else lines[i]+=(lines[i]?" ":"")+word;
  }
  return lines;
 }).join("<br>");
 const names=traces.map(t=>bottomLegend&&t.name?wrap(t.name):t.name);
 if(bottomLegend){
  const entries=traces.filter(t=>t.showlegend!==false).length;
  const rows=Math.ceil(entries/Math.max(1,Math.floor(width/entry)));
  const lines=Math.max(1,...names.filter(Boolean).map(n=>n.split("<br>").length));
  const axisSpace=85;
  layout.margin.b=Math.max(layout.margin.b,axisSpace+rows*lines*chartType.legend*1.45+12);
  layout.height=Math.max(layout.height,layout.margin.t+layout.margin.b+220);
  layout.legend.y=-axisSpace/(layout.height-layout.margin.t-layout.margin.b);
  layout.legend.yanchor="top";
 }
 return traces.map((trace,index)=>{
  const result={...trace,...(names[index]?{name:names[index]}:{}),textfont:font(trace.textfont,chartType.cell),
   hoverlabel:{...trace.hoverlabel,font:font(trace.hoverlabel?.font,chartType.legend)}};
  if(trace.colorbar)result.colorbar={...trace.colorbar,
   tickfont:font(trace.colorbar.tickfont,chartType.tick),title:title(trace.colorbar.title)};
  if(trace.legendgrouptitle)result.legendgrouptitle={...trace.legendgrouptitle,
   font:font(trace.legendgrouptitle.font,chartType.axis,500)};
  return result;
 });
}
const plotDimensions=new WeakMap();
const linkedTimePlots=new WeakSet();
let syncingTime=false;
function linkTimePlot(target){
 if(!["policy-trend","post-counts"].includes(target.id)||linkedTimePlots.has(target))return;
 linkedTimePlots.add(target);
 target.on("plotly_relayout",event=>{
  if(syncingTime)return;
  const update={};
  if(event["xaxis.autorange"]===true)update["xaxis.autorange"]=true;
  else if(event["xaxis.range"])update["xaxis.range"]=event["xaxis.range"];
  else if(event["xaxis.range[0]"]!=null&&event["xaxis.range[1]"]!=null)
   update["xaxis.range"]=[event["xaxis.range[0]"],event["xaxis.range[1]"]];
  else return;
  if(update["xaxis.range"])update["xaxis.autorange"]=false;
  const peer=get(target.id==="policy-trend"?"post-counts":"policy-trend");
  if(!peer.layout)return;
  syncingTime=true;
  Plotly.relayout(peer,update).finally(()=>{syncingTime=false;});
 });
}
const plotResizeObserver=new ResizeObserver(entries=>{
 for(const {target} of entries){
  const size=plotDimensions.get(target),width=Math.round(target.clientWidth);
  if(!size||width<=0||width===size.width)continue;
  size.width=width;
  plot(target.id,size.traces,size.extra);
 }
});
function plot(id,traces,extra={}){
 const target=get(id);
 const layout={height:350,paper_bgcolor:"#fff",plot_bgcolor:"#fff",
  margin:{l:65,r:35,t:20,b:100},font:{family:"system-ui",color:"#192920"},
  xaxis:{automargin:true},yaxis:{automargin:true,ticksuffix:"%",rangemode:"tozero"},
  legend:{orientation:"h",y:-.35},...extra,
  autosize:false,width:Math.max(1,Math.round(target.clientWidth))};
 const styledTraces=chartTypography(traces,layout);
 plotDimensions.set(target,{width:layout.width,height:layout.height,
  margin:{...layout.margin},traces,extra});
 return Plotly.react(target,styledTraces,layout,
  {responsive:false,displaylogo:false,displayModeBar:false}).then(()=>{
   plotResizeObserver.observe(target);
   linkTimePlot(target);
  });
}
