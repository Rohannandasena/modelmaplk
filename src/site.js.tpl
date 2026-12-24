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
 const step=()=>((rail.firstElementChild?.offsetWidth||280)+14)*2;
 const edge=()=>{$("#prev").disabled=rail.scrollLeft<8;$("#next").disabled=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-8};
 rail.addEventListener("scroll",edge,{passive:true});
 /* hovering an arrow keeps the row gliding in that direction */
 let dir=0,raf=0;
 const glide=()=>{if(!dir){raf=0;return}rail.scrollLeft+=dir*7;edge();raf=requestAnimationFrame(glide)};
 [["#prev",-1],["#next",1]].forEach(([sel,d])=>{const b=$(sel);
  b.addEventListener("pointerenter",e=>{if(e.pointerType!=="mouse")return;dir=d;rail.style.scrollBehavior="auto";rail.style.scrollSnapType="none";if(!raf)raf=requestAnimationFrame(glide)});
  b.addEventListener("pointerleave",()=>{dir=0;rail.style.scrollBehavior="";rail.style.scrollSnapType=""});
 });addEventListener("resize",edge);setTimeout(edge,300);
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

/* ---------- motion (like Kotiya Trails) ---------- */
const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;
const hdr=document.querySelector("header");
if(hdr){const onS=()=>hdr.classList.toggle("scrolled",scrollY>8);addEventListener("scroll",onS,{passive:true});onS()}
if(!reduce){
 /* hero: words rise one by one, then the rest */
 const h=$(".hero h1");
 if(h){const words=h.textContent.trim().split(/\s+/);h.innerHTML=words.map((w,i)=>`<span class="w" style="--d:${i}">${w.replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]))}</span>`).join(" ")}
 $$(".hero .sub,.hero .search,.hero .stats,.hero .hart").forEach((el,i)=>{el.classList.add("rise");el.style.setProperty("--d",i+3)});
 /* scroll reveal */
 if("IntersectionObserver" in window){
  document.documentElement.classList.add("reveal-on");
  const SEL=["main .head",".tiles > *","main .crown","main .steps > li","main .flags","main .glist > a","main .org","main .g","main .notlisted","main .lform","main .legend",".article > *",".fgrid > *"];
  const items=$$(SEL.join(",")).filter(el=>!el.closest(".hero")&&el.getBoundingClientRect().top>innerHeight*.92);
  items.forEach(el=>{el.dataset.reveal="";const p=el.parentElement;if(p&&p.matches(".tiles,.steps,.glist,.grid,.groom,.crowns,.rail"))el.style.setProperty("--stagger",String([...p.children].indexOf(el)%4))});
  const io=new IntersectionObserver(es=>{for(const e of es){if(!e.isIntersecting)continue;e.target.classList.add("in");io.unobserve(e.target)}},{rootMargin:"0px 0px -8% 0px",threshold:.12});
  items.forEach(el=>io.observe(el));
  const countUp=el=>{const end=+el.dataset.count;if(!isFinite(end))return;const t0=performance.now();const st=t=>{const k=Math.min(1,(t-t0)/1200);el.textContent=Math.round(end*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(st)};requestAnimationFrame(st)};
  $$("[data-count]").forEach(el=>{el.textContent="0";setTimeout(()=>countUp(el),700)});
  setTimeout(()=>items.forEach(el=>{if(el.getBoundingClientRect().top<innerHeight)el.classList.add("in")}),2500);
 }
}
}
