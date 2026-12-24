{
const T=__T__;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
let L="en";
try{const s=localStorage.getItem("mm-lang");if(T[s])L=s}catch(_){}
const get=(o,k)=>k.split(".").reduce((a,p)=>a==null?a:a[p],o);

function apply(){
 const t=T[L];
 document.documentElement.lang=L;
 $$("[data-t]").forEach(el=>{const v=get(t,el.dataset.t);if(typeof v==="string")el.textContent=v});
 $$("[data-ph]").forEach(el=>{const v=get(t,el.dataset.ph);if(typeof v==="string")el.placeholder=v});
 $$(".langs button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.l===L));
}
$$(".langs button").forEach(b=>b.addEventListener("click",()=>{L=b.dataset.l;try{localStorage.setItem("mm-lang",L)}catch(_){}apply()}));

/* directory filters */
const dir=$("#dir");
if(dir){
 let type="all";
 const h=location.hash.slice(1);if(["agency","academy","photo"].includes(h))type=h;
 const q0=new URLSearchParams(location.search).get("q");if(q0)$("#dq").value=q0;
 const filter=()=>{
  const q=$("#dq").value.trim().toLowerCase(),c=$("#city").value;let n=0;
  $$(".org").forEach(o=>{const ok=(type==="all"||o.dataset.type===type)&&(c==="all"||o.dataset.city===c)&&(!q||(o.dataset.name+" "+o.dataset.city.toLowerCase()).includes(q));o.hidden=!ok;if(ok)n++});
  $$(".featrow").forEach(f=>f.hidden=!f.querySelector(".org:not([hidden])"));
  $("#empty").hidden=n>0;
  $$("#chips button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.k===type));
 };
 $("#chips").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;type=b.dataset.k;filter()});
 $("#dq").addEventListener("input",filter);
 $("#city").addEventListener("change",filter);
 filter();
}

/* titleholder rail */
const rail=$("#rail");
if(rail){
 const step=()=>(rail.firstElementChild?.offsetWidth||280)+14;
 $("#prev").addEventListener("click",()=>rail.scrollBy({left:-step(),behavior:"smooth"}));
 $("#next").addEventListener("click",()=>rail.scrollBy({left:step(),behavior:"smooth"}));
 rail.addEventListener("keydown",e=>{if(e.key==="ArrowRight"){e.preventDefault();rail.scrollBy({left:step(),behavior:"smooth"})}if(e.key==="ArrowLeft"){e.preventDefault();rail.scrollBy({left:-step(),behavior:"smooth"})}});
}

/* listing form (Web3Forms) */
const f=$("#lform");
if(f){
 f.addEventListener("submit",async e=>{
  e.preventDefault();
  const m=$("#fmsg"),b=f.querySelector("button[type=submit]");b.disabled=true;m.textContent="";
  try{
   const r=await fetch("https://api.web3forms.com/submit",{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify(Object.fromEntries(new FormData(f)))});
   const j=await r.json();
   if(!j.success)throw 0;
   f.reset();m.textContent=T[L].fok;
  }catch(_){m.textContent=T[L].fer}
  b.disabled=false;
 });
}

apply();
}
