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
  Plotly.relayout(target,{width,height:size.height,margin:{...size.margin}});
 }
});
function plot(id,traces,extra={}){
 const target=get(id);
 const layout={height:350,paper_bgcolor:"#fff",plot_bgcolor:"#fff",
  margin:{l:65,r:35,t:20,b:100},font:{family:"system-ui",color:"#192920"},
  xaxis:{automargin:true},yaxis:{automargin:true,ticksuffix:"%",rangemode:"tozero"},
  legend:{orientation:"h",y:-.35},...extra,
  autosize:false,width:Math.max(1,Math.round(target.clientWidth))};
 plotDimensions.set(target,{width:layout.width,height:layout.height,
  margin:{...layout.margin}});
 return Plotly.react(target,traces,layout,
  {responsive:false,displaylogo:false,displayModeBar:false}).then(()=>{
   plotResizeObserver.observe(target);
   linkTimePlot(target);
  });
}
