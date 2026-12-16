function jointDistribution(r,nonzero){
 get("joint").querySelector("h2").textContent="Joint policy–expression distribution (n = "+fmt(r.jointN)+")";
 const values=d.scoreValues;
 const xCounts=values.map((_,x)=>sum(r.joint.map(row=>row[x])));
 const yCounts=r.joint.map(sum);
 const z=r.joint.map((row,y)=>row.map((n,x)=>
  nonzero&&(x===3||y===3)?null:pct(n,r.jointN)));
 const hover="%{y:.1f}% (%{customdata:,} records)<extra></extra>";
 plot("joint-plot",[
  {type:"heatmap",x:values,y:values,z,customdata:r.joint,
   text:z.map(row=>row.map(v=>v==null||v===0?"":v<.1?"<0.1%":v.toFixed(1))),
   texttemplate:"%{text}",textfont:{size:chartType.cell},
   hoverongaps:false,xgap:1,ygap:1,zmin:0,zmax:100,
   colorscale:[[0,"#f5f6fb"],[.1,"#c4daee"],[.35,"#8e94ce"],
    [.65,"#9864ae"],[1,"#8b246e"]],
   colorbar:{title:{text:"Cell share",font:{size:chartType.legend}},tickfont:{size:chartType.tick},
    ticksuffix:"%",thickness:16,
    x:1.08,y:.36,len:.72},
   hovertemplate:"X %{x} · Y %{y}<br>%{z:.2f}% (%{customdata:,} records)<extra></extra>"},
  {type:"bar",x:values,y:xCounts.map(n=>pct(n,r.jointN)),customdata:xCounts,
   yaxis:"y2",marker:{color:xColors},
   hovertemplate:"Policy X=%{x}<br>"+hover},
  {type:"bar",orientation:"h",y:values,x:yCounts.map(n=>pct(n,r.jointN)),
   customdata:yCounts,xaxis:"x2",marker:{color:yColors},
   hovertemplate:"Expression Y=%{y}<br>%{x:.1f}% (%{customdata:,} records)<extra></extra>"}
 ],{height:520,showlegend:false,bargap:.15,margin:{l:95,r:120,t:25,b:80},
  font:{family:"system-ui",color:"#192920",size:chartType.legend},
  xaxis:{domain:[0,.75],range:[-3.5,3.5],dtick:1,
   tickfont:{size:chartType.tick},
   title:{text:"Restrictive ← Policy X → Open",font:{size:chartType.axis,color:xColors[1]}}},
  yaxis:{domain:[0,.72],range:[-3.5,3.5],dtick:1,
   tickfont:{size:chartType.tick},
   title:{text:"Respectful ← Expression Y → Hostile",font:{size:chartType.axis,color:yColors[5]}}},
  xaxis2:{domain:[.79,1],anchor:"y",range:[0,100],dtick:50,ticksuffix:"%",
   tickfont:{size:chartType.tick},
   title:{text:"Expression share",font:{size:chartType.axis,color:yColors[5]}}},
  yaxis2:{domain:[.78,1],anchor:"x",range:[0,100],dtick:50,ticksuffix:"%",
   tickfont:{size:chartType.tick},
   title:{text:"Policy share",font:{size:chartType.axis,color:xColors[1]}}}
 });
 get("joint-note").textContent=(nonzero?
  "Zero and null on either axis are excluded.":"Null on either axis is excluded.")+
  " Marginal bars sum the heatmap columns and rows and use the same denominator.";
}
