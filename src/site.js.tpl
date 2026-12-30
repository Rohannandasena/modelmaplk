{
const T=__T__;
const S=__S__;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
let L="en";
const HL=document.documentElement.lang;
if(HL!=="en"&&T[HL])L=HL;else{try{const s=localStorage.getItem("mm-lang");if(T[s])L=s}catch(_){}
 if(L!=="en"){const t=document.querySelector('.langs button[data-l="'+L+'"][data-href]');if(t){location.replace(t.dataset.href+location.search+location.hash)}}}
const get=(o,k)=>k.split(".").reduce((a,p)=>a==null?a:a[p],o);

function apply(){
 const t=T[L];
 document.documentElement.lang=L;
 $$("[data-t]").forEach(el=>{const v=get(t,el.dataset.t);if(typeof v==="string")el.textContent=v});
 $$(".tx").forEach(el=>{if(el.dataset.en==null)el.dataset.en=el.textContent;el.textContent=(L!=="en"&&el.dataset[L])||el.dataset.en});
 $$(".gb").forEach(d=>{const has=d.parentElement.querySelector('.gb[data-gl="'+L+'"]');d.hidden=d.dataset.gl!==(has?L:"en")});
 $$("[data-ph]").forEach(el=>{const v=get(t,el.dataset.ph);if(typeof v==="string")el.placeholder=v});
 $$(".langs button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.l===L));
}
$$(".langs button").forEach(b=>b.addEventListener("click",()=>{L=b.dataset.l;try{localStorage.setItem("mm-lang",L)}catch(_){}if(b.dataset.href&&b.dataset.href!==location.pathname){location.href=b.dataset.href+location.search+location.hash;return}apply()}));

/* titleholder tabs */
$$(".thtabs button").forEach(b=>b.addEventListener("click",()=>{
 $$(".thtabs button").forEach(x=>x.setAttribute("aria-selected",x===b));
 $$(".thgroup").forEach(g=>{g.hidden=g.dataset.g!==b.dataset.g;if(!g.hidden)g.querySelectorAll(".crowns > *").forEach(c=>c.classList.add("reveal-on","in"))});
 try{history.replaceState(null,"","#"+b.dataset.g)}catch(_){}
}));
if(location.hash==="#men"){const b=document.querySelector('.thtabs button[data-g="men"]');b&&b.click()}

/* course enquiry forms */
$$("form.w3f").forEach(f=>{
 const age=f.querySelector('[name=age]'),g=f.querySelector('.guard'),gi=g&&g.querySelector("input"),done=f.parentElement.querySelector(".edone");
 const sync=()=>{if(!g)return;const u=age.value!==""&&+age.value<18;g.hidden=!u;g.classList.toggle("open",u);gi.required=u;if(!u)gi.value=""};
 if(age)age.addEventListener("input",sync);
 f.addEventListener("submit",async e=>{
  e.preventDefault();
  const m=f.querySelector(".fmsg"),b=f.querySelector("button[type=submit]");b.disabled=true;b.classList.add("busy");m.textContent="";
  try{
   const d=Object.fromEntries(new FormData(f));d.page=location.href;if(!d.guardian)delete d.guardian;const who=(d.name||d.organiser||"").trim();if(who)d.from_name=who.slice(0,60)+" via Model Map LK";
   const r=await fetch("https://api.web3forms.com/submit",{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify(d)});
   const j=await r.json();if(!j.success)throw 0;
   f.reset();sync();
   if(done){f.hidden=true;done.hidden=false;done.classList.add("show")}else m.textContent=T[L].eok;
  }catch(_){m.textContent=T[L].fer}
  b.disabled=false;b.classList.remove("busy");
 });
 if(done)done.querySelector(".eagain").addEventListener("click",()=>{done.hidden=true;f.hidden=false});
});

/* directory filters: everything updates instantly and is kept in the address */
const dir=$("#dir");
if(dir){
 let type="all";
 const P=new URLSearchParams(location.search),h=location.hash.slice(1);
 if(["agency","academy","photo","designer"].includes(h))type=h;
 if(P.get("q"))$("#dq").value=P.get("q");
 if(P.get("city")&&[...$("#city").options].some(o=>o.value===P.get("city")))$("#city").value=P.get("city");
  const orgs=$$(".org");
 const filter=(save=true)=>{
  const q=$("#dq").value.trim().toLowerCase(),c=$("#city").value,chk=!!$("#fchk")?.checked,con=!!$("#fcon")?.checked,srt=$("#fsort")?.value||"rank";let n=0;
  orgs.forEach(o=>{const d=o.dataset;const ok=(type==="all"||d.type===type)&&(c==="all"||d.city===c)&&(!chk||d.checked==="1")&&(!con||d.contact==="1")&&(!q||(d.name+" "+d.city.toLowerCase()+" "+(d.desc||"")).includes(q));o.hidden=!ok;if(ok)n++});
  $$(".grid").forEach(g=>{const it=[...g.children].filter(x=>x.classList.contains("org"));it.sort((a,b)=>srt==="az"?a.dataset.name.localeCompare(b.dataset.name):(+a.dataset.rank-+b.dataset.rank)).forEach(x=>g.appendChild(x))});
  $$(".featrow").forEach(f=>f.hidden=!f.querySelector(".org:not([hidden])"));
  $$(".dgroup").forEach(f=>{f.hidden=!f.querySelector(".org:not([hidden])");const cnt=f.querySelector(".dgcount");if(cnt)cnt.textContent=f.querySelectorAll(".org:not([hidden])").length});
  $("#empty").hidden=n>0;const fn=$("#fn");if(fn)fn.textContent=n;
  $$("#chips button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.k===type));
  const active=q||c!=="all"||chk||con||srt!=="rank"||type!=="all";const fc=$("#fclr");if(fc)fc.hidden=!active;
  if(save){try{const u=new URLSearchParams();if(q)u.set("q",q);if(c!=="all")u.set("city",c);if(chk)u.set("checked","1");if(con)u.set("contact","1");if(srt!=="rank")u.set("sort",srt);
   history.replaceState(null,"",location.pathname+(u.toString()?"?"+u:"")+(type!=="all"?"#"+type:""))}catch(_){}}
 };
 $("#chips").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;type=b.dataset.k;filter()});
 {const dq=$("#dq"),w=document.createElement("div");w.className="dqwrap";dq.parentNode.insertBefore(w,dq);w.appendChild(dq);
  const D=S.filter(x=>["Agency","Academy","Photographer","City"].includes(x.k));
  suggest(dq,w,D,D.filter(x=>x.k!=="City").slice(0,5),"dsugg",x=>{if(x.k==="City"){const c=$("#city");if([...c.options].some(o=>o.value===x.l)){c.value=x.l;dq.value=""}else dq.value=x.l;filter();return true}return false});
  dq.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();filter()}});
  dq.addEventListener("search",()=>filter());
  dq.addEventListener("input",()=>{if(!dq.value)filter()});}
 ["#city","#fchk","#fcon","#fsort"].forEach(s=>$(s)?.addEventListener("change",()=>filter()));
 
 addEventListener("hashchange",()=>{const k=location.hash.slice(1);if(["all","agency","academy","photo","designer"].includes(k)){type=k;filter(false)}});
 filter(false);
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
   const d=Object.fromEntries(new FormData(f));
   d.subject="New listing: "+[(d.business||"").trim(),[d.type,d.city].filter(Boolean).join(", ")].filter(Boolean).join(" · ");if((d.business||"").trim())d.from_name=d.business.trim().slice(0,60)+" via Model Map LK";if(!d.email)delete d.email;
   const r=await fetch("https://api.web3forms.com/submit",{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify(d)});
   const j=await r.json();
   if(!j.success)throw 0;
   f.reset();m.textContent=T[L].fok;
  }catch(_){m.textContent=T[L].fer}
  b.disabled=false;
 });
}

apply();

/* search suggestions (home search and directory search) */
function suggest(inp,wrap,src,pop,id,onPick){
 const box=document.createElement("ul");box.className="sugg";box.id=id;box.setAttribute("role","listbox");box.hidden=true;wrap.appendChild(box);
 inp.setAttribute("role","combobox");inp.setAttribute("aria-autocomplete","list");inp.setAttribute("aria-controls",id);inp.setAttribute("aria-expanded","false");inp.autocomplete="off";
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 let list=[],act=-1;
 const hl=(t,q)=>{if(!q)return esc(t);const i=t.toLowerCase().indexOf(q);return i<0?esc(t):esc(t.slice(0,i))+"<mark>"+esc(t.slice(i,i+q.length))+"</mark>"+esc(t.slice(i+q.length))};
 const show=()=>{
  const q=inp.value.trim().toLowerCase();
  if(!q){list=pop}else{
   list=src.map(x=>{const l=x.l.toLowerCase(),o=(x.k+" "+(x.x||"")).toLowerCase();const s=l.startsWith(q)?3:l.split(/\s+/).some(w=>w.startsWith(q))?2:l.includes(q)?1:o.includes(q)?.5:0;return[s,x]}).filter(a=>a[0]>0).sort((a,b)=>b[0]-a[0]).slice(0,7).map(a=>a[1]);
  }
  act=-1;
  box.innerHTML=(q?"":`<li class="sh">${esc(T[L].sugpop)}</li>`)+(list.length?list.map((x,i)=>`<li role="option" id="${id}${i}" data-i="${i}"><a href="${esc(x.u)}"><span class="sl">${hl(x.l,q)}</span><span class="sk">${esc(x.k)}${x.x?" · "+esc(x.x):""}</span></a></li>`).join(""):`<li class="sh">${esc(T[L].sugnone)}</li>`);
  box.hidden=false;inp.setAttribute("aria-expanded","true");
 };
 const hide=()=>{box.hidden=true;inp.setAttribute("aria-expanded","false");inp.removeAttribute("aria-activedescendant")};
 const mark=()=>{box.querySelectorAll("li[role=option]").forEach((li,i)=>li.classList.toggle("on",i===act));if(act>=0)inp.setAttribute("aria-activedescendant",id+act)};
 const pick=x=>{if(onPick&&onPick(x)){hide();return}location.href=x.u};
 box.addEventListener("click",e=>{const li=e.target.closest("li[role=option]");if(!li)return;e.preventDefault();pick(list[+li.dataset.i])});
 inp.addEventListener("input",show);inp.addEventListener("focus",show);
 inp.addEventListener("keydown",e=>{
  if(box.hidden)return;
  if(e.key==="ArrowDown"){e.preventDefault();act=Math.min(act+1,list.length-1);mark()}
  else if(e.key==="ArrowUp"){e.preventDefault();act=Math.max(act-1,-1);mark()}
  else if(e.key==="Enter"&&act>=0){e.preventDefault();e.stopImmediatePropagation();pick(list[act])}
  else if(e.key==="Enter"){hide()}
  else if(e.key==="Escape"){hide()}
 });
 document.addEventListener("pointerdown",e=>{if(!wrap.contains(e.target))hide()});
}
const sq=$("#sq");
if(sq){const POP=[0,3,S.findIndex(x=>x.k==="Guide"),S.findIndex(x=>x.k==="Titleholder")].filter(i=>i>=0).map(i=>S[i]);suggest(sq,$("#sform"),S,POP,"sugg")}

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
  const SEL=["main .head",".tiles > *","main .crown",".stepgrid > *",".flagcard",".flaglist > li",".groomgrid > *",".gvgrid > a","main .org","main .g","main .notlisted","main .lform","main .legend",".article > *",".fgrid > *"];
  const items=$$(SEL.join(",")).filter(el=>!el.closest(".hero")&&el.getBoundingClientRect().top>innerHeight*.92);
  items.forEach(el=>{el.dataset.reveal="";const p=el.parentElement;if(p&&p.matches(".tiles,.stepgrid,.flaglist,.gvgrid,.grid,.groomgrid,.crowns,.rail"))el.style.setProperty("--stagger",String([...p.children].indexOf(el)%4))});
  const io=new IntersectionObserver(es=>{for(const e of es){if(!e.isIntersecting)continue;e.target.classList.add("in");io.unobserve(e.target)}},{rootMargin:"0px 0px -8% 0px",threshold:.12});
  items.forEach(el=>io.observe(el));
  const countUp=el=>{const end=+el.dataset.count;if(!isFinite(end))return;const t0=performance.now();const st=t=>{const k=Math.min(1,(t-t0)/1200);el.textContent=Math.round(end*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(st)};requestAnimationFrame(st)};
  $$("[data-count]").forEach(el=>{el.textContent="0";setTimeout(()=>countUp(el),700)});
  setTimeout(()=>items.forEach(el=>{if(el.getBoundingClientRect().top<innerHeight)el.classList.add("in")}),2500);
 }
}

/* grooming tabs */
$$(".grtabs button").forEach(b=>b.addEventListener("click",()=>{
 $$(".grtabs button").forEach(x=>x.setAttribute("aria-selected",x===b));
 $$(".grpanel").forEach(p=>{p.hidden=p.dataset.g!==b.dataset.g;if(!p.hidden)p.querySelectorAll(".reveal").forEach(c=>c.classList.add("in"))});
 try{history.replaceState(null,"","#"+b.dataset.g)}catch(_){}
}));
(()=>{const h=location.hash.slice(1);const g=h.startsWith("women")?"women":h.startsWith("men")?"men":null;if(g){const b=document.querySelector('.grtabs button[data-g="'+g+'"]');if(b){b.click();if(h.includes("-")){const t=document.getElementById(h);t&&setTimeout(()=>t.scrollIntoView(),50)}}}})();

/* WhatsApp channel pop-up: once, after reading half the page; hidden for 14 days after closing, for good after following */
(()=>{const pop=document.getElementById("chpop");if(!pop)return;
 let st={};try{st=JSON.parse(localStorage.getItem("mm-ch")||"{}")}catch(_){}
 if(st.f||(st.c&&Date.now()-st.c<12096e5))return;
 const save=o=>{try{localStorage.setItem("mm-ch",JSON.stringify(o))}catch(_){}};
 const inline=document.querySelector(".chband");let shown=false;
 const show=()=>{if(shown)return;if(inline){const r=inline.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0)return}shown=true;pop.hidden=false;requestAnimationFrame(()=>pop.classList.add("in"));removeEventListener("scroll",onS)};
 const onS=()=>{const h=document.documentElement;if((scrollY+innerHeight)/h.scrollHeight>.45)show()};
 addEventListener("scroll",onS,{passive:true});
 const hide=()=>{pop.classList.remove("in");setTimeout(()=>pop.hidden=true,300)};
 document.getElementById("chx").addEventListener("click",()=>{save({c:Date.now()});hide()});
 document.getElementById("chgo").addEventListener("click",()=>{save({f:1});hide()});
})();

/* floating CTA: hide while the page top, the section it points to, the footer or the channel pop-up is on screen */
(()=>{const f=document.getElementById("fcta");if(!f||!("IntersectionObserver" in window))return;
 const a=f.querySelector("a"),tgt=document.querySelector(a.getAttribute("href")),pop=document.getElementById("chpop");
 const watch=[document.querySelector(".lphero"),tgt,document.querySelector("footer")].filter(Boolean),on=new Set();
 const upd=()=>f.classList.toggle("off",on.size>0||!!(pop&&pop.classList.contains("in")));
 const io=new IntersectionObserver(es=>{es.forEach(x=>x.isIntersecting?on.add(x.target):on.delete(x.target));upd()});
 watch.forEach(w=>io.observe(w));
 if(pop){const mo=new MutationObserver(upd);mo.observe(pop,{attributes:true,attributeFilter:["class","hidden"]})}
 upd()})();
}
