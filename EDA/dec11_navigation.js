const sectionLinks=[...document.querySelectorAll(".section-nav a")];
sectionLinks.forEach(a=>{a.dataset.label=a.textContent;a.setAttribute("aria-label",a.textContent);});
const sectionTargets=sectionLinks.map(a=>document.querySelector(a.hash));
const sectionJump=document.getElementById("section-jump");
sectionJump.replaceChildren(...sectionLinks.map(a=>new Option(a.textContent,a.hash)));
function openSection(hash){
 if(hash==="#codebook")document.querySelector("#codebook details")?.setAttribute("open","");
}
sectionLinks.forEach(a=>a.addEventListener("click",()=>openSection(a.hash)));
sectionJump.addEventListener("change",()=>{
 openSection(sectionJump.value);
 location.hash=sectionJump.value;
});
let sectionUpdatePending=false;
function updateCurrentSection(){
 sectionUpdatePending=false;
 let current=0;
 for(let i=0;i<sectionTargets.length;i++){
  if(sectionTargets[i].getBoundingClientRect().top<=120)current=i;
 }
 if(window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-4)
  current=sectionLinks.length-1;
 sectionLinks.forEach((a,i)=>{
  if(i===current)a.setAttribute("aria-current","location");
  else a.removeAttribute("aria-current");
 });
 sectionJump.value=sectionLinks[current].hash;
}
window.addEventListener("scroll",()=>{
 if(!sectionUpdatePending){sectionUpdatePending=true;requestAnimationFrame(updateCurrentSection);}
},{passive:true});
window.addEventListener("resize",updateCurrentSection);
updateCurrentSection();
