function postTrendView(){
 const unit=get("trend-unit").value;
 const isPost=unit==="posts",combined=unit==="combined";
 const noun=combined?"records":isPost?"posts":"comments";
 const quarters=combined?postMetrics.combinedQuarters:
  isPost?postMetrics.quarters:postMetrics.commentsQuarters;
 const exclude=get("post-zero-mode").value==="nonzero";
 const rows=quarters.map(r=>({policy:r.xCounts,joint:r.hist}));
 get("trend-title").textContent="Trends of scored "+noun+", 2015–2025";
 get("trend-intro").innerHTML="These charts describe <strong>scored "+noun+
  "</strong>. For each quarter, the <strong>denominator</strong> is <strong>all "+
  noun+" with a valid policy score, including X = 0</strong>."+
  (combined?" Posts and comments are pooled; comments contribute most records.":"");
 get("policy-trend-title").textContent="Policy direction and strength by quarter "+
  "(Denominator of each point is the number of "+noun+" with a valid policy score in that quarter)";
 get("count-title").textContent="Quarterly "+(combined?"record":isPost?"post":"comment")+" counts";
 get("post-sparse-note").hidden=!isPost;
 get("post-policy-note").textContent="";
 plot("policy-trend",[
  trend("Broadly restrict immigrant work (−3/−2)","#245c95",rows,[0,1]),
  trend("Tighten work rules for specific cases (−1)","#4f91cb",rows,[2]),
  trend("Broadly expand immigrant work access (+2/+3)","#ad4b12",rows,[5,6]),
  trend("Ease work rules for specific cases (+1)","#df9750",rows,[4]),
  ...(exclude?[]:[trend("No expressed policy direction (0)",gray,rows,[3])])
 ],{height:440,uirevision:"post-time",margin:{l:65,r:35,t:30,b:115},
  legend:{orientation:"h",y:-.25,font:{size:chartType.legend},entrywidth:.5,entrywidthmode:"fraction",itemclick:"toggleothers",itemdoubleclick:false},
  xaxis:{type:"category",tickangle:-45,dtick:2},
  yaxis:{autorange:true,uirevision:unit,ticksuffix:"%",rangemode:"tozero"},
  shapes:isPost?[{type:"rect",xref:"x",yref:"paper",x0:27.5,x1:31.5,
   y0:0,y1:1,fillcolor:"#e6ddc4",opacity:.3,line:{width:0},layer:"below"}]:[],
  annotations:isPost?[{xref:"x",yref:"paper",x:29.5,y:1.08,showarrow:false,
   text:"2022: low post counts; Q1/Q3 below n=100",font:{size:chartType.caption}}]:[]});
 plot("post-counts",[
  {name:combined?"Total records":isPost?"Total posts":"Total comments",values:quarters.map(r=>r.n),color:gray},
  {name:"Valid X",
   values:quarters.map(r=>r.nx),color:xColors[1]},
  {name:"Nonzero X",
   values:quarters.map(r=>sum(r.xCounts)-r.xCounts[3]),color:xColors[4]}
 ].map(r=>({type:"bar",name:r.name,x:postPeriods,y:r.values,
  marker:{color:r.color},hovertemplate:"%{x}<br>%{y:,} "+noun+"<extra>"+r.name+"</extra>"})),
  {height:420,uirevision:"post-time",barmode:"group",margin:{l:65,r:35,t:10,b:100},
   legend:{orientation:"h",y:-.3,font:{size:chartType.axis}},
   xaxis:{type:"category",tickangle:-45,dtick:2},
   yaxis:{title:{text:"Number of "+noun},autorange:true,uirevision:unit,
    ticksuffix:"",rangemode:"tozero"}});
}
get("post-zero-mode").addEventListener("change",postTrendView);
get("trend-unit").addEventListener("change",()=>{
 postTrendView();
 window.dispatchEvent(new Event("record-unit-change"));
});
postTrendView();
