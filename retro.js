/* Retro-futuristic layer — see _build/UPGRADES.md */
(function(){
"use strict";
var d=document,r=d.documentElement,w=window,RM=matchMedia("(prefers-reduced-motion: reduce)"),SYS=matchMedia("(prefers-color-scheme: dark)");
function rm(){return RM.matches}
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||d).querySelectorAll(s))}
function el(t,a,h){var e=d.createElement(t);if(a)for(var k in a)e.setAttribute(k,a[k]);if(h!=null)e.innerHTML=h;return e}
function typing(e){var t=e.target;return t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))}

/* 15,40,41 effective theme */
function dark(){return r.dataset.theme?r.dataset.theme==="dark":SYS.matches}
var tc=$('meta[name="theme-color"]');if(!tc){tc=el("meta",{name:"theme-color"});d.head.appendChild(tc)}
function sync(){var k=dark();r.classList.toggle("vp-dark",k);tc.setAttribute("content",k?"#10141C":"#E9EAE6")}
sync();(SYS.addEventListener?SYS.addEventListener("change",sync):SYS.addListener(sync));
/* 72 toast + live region */
var live=el("div",{"class":"vp-toast",role:"status","aria-live":"polite"});d.body.appendChild(live);var tt;
function toast(m){live.textContent=m;live.classList.add("on");clearTimeout(tt);tt=setTimeout(function(){live.classList.remove("on")},2200)}
/* 39 theme toggle announce */
var th=d.getElementById("theme");
if(th)th.addEventListener("click",function(){setTimeout(function(){sync();toast((dark()?"Dark":"Light")+" mode")},0)});
function toggleTheme(){if(th)th.click()}

/* 6 power-on, once per visit */
try{if(!sessionStorage.getItem("vp-boot")&&r.classList.contains("vp-dark")&&!rm()){sessionStorage.setItem("vp-boot",1);var bt=el("div",{"class":"vp-boot","aria-hidden":"true"});d.body.appendChild(bt);setTimeout(function(){bt.remove()},900)}}catch(e){}

/* 16,17,28 scroll beam / header / rewind */
var head=$(".site-head"),beam;
if(head){beam=el("div",{"class":"vp-beam","aria-hidden":"true"});head.appendChild(beam)}
var top=el("button",{"class":"vp-top",type:"button","aria-label":"Back to top",title:"Back to top"},"◀◀");d.body.appendChild(top);
top.addEventListener("click",function(){w.scrollTo({top:0,behavior:rm()?"auto":"smooth"});var t=$(".skip")||d.body;});
var tick=false;
function onScroll(){tick=false;var y=w.scrollY,h=r.scrollHeight-innerHeight;
  r.classList.toggle("vp-scrolled",y>8);r.classList.toggle("vp-far",y>innerHeight*1.4);
  if(beam&&!r.classList.contains("vp-leave"))beam.style.setProperty("--p",h>0?Math.min(1,y/h).toFixed(4):0)}
w.addEventListener("scroll",function(){if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
/* 18 leaving beam */
d.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a||e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  if(a.target==="_blank"||a.hasAttribute("download")||a.origin!==location.origin||(a.pathname===location.pathname&&a.hash))return;
  r.classList.add("vp-leave")});
w.addEventListener("pageshow",function(){r.classList.remove("vp-leave");onScroll()});
/* 20 menu cascade */
$$(".site-nav>a").forEach(function(a,i){a.style.setProperty("--i",i)});

/* 30 prefetch */
if(w.HTMLScriptElement&&HTMLScriptElement.supports&&HTMLScriptElement.supports("speculationrules")){
  var sr=el("script",{type:"speculationrules"});sr.textContent=JSON.stringify({prefetch:[{where:{and:[{href_matches:"/*"},{not:{href_matches:"/*.pdf"}},{not:{href_matches:"/media-kit/*"}}]},eagerness:"moderate"}]});d.head.appendChild(sr)
}else{var done={};function pf(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a||a.origin!==location.origin||done[a.pathname]||a.pathname===location.pathname||/\.pdf$/.test(a.pathname))return;
  done[a.pathname]=1;d.head.appendChild(el("link",{rel:"prefetch",href:a.pathname}))}
  d.addEventListener("pointerover",pf,{passive:true});d.addEventListener("touchstart",pf,{passive:true})}

/* 50 image fade-in */
$$("main img").forEach(function(i){if(i.complete)return;i.classList.add("vp-fade");function on(){i.classList.add("vp-in")}i.addEventListener("load",on,{once:true});i.addEventListener("error",on,{once:true})});

/* ---- articles 36,43,44,45,48,49,55 ---- */
var pr=$(".ap-body .prose")||$("article .prose");
if(pr){
  $$("p a[href^='http'],li a[href^='http']",pr).forEach(function(a){if(a.host!==location.host&&!a.querySelector("img")&&!a.className)a.classList.add("vp-ext")});
  var used={},hs=$$("h2,h3,h4",pr).filter(function(h){return !h.closest("aside,.vp-toc,.ap-rel,[class*='buy']")&&(h.textContent||"").trim().length>1});
  hs.forEach(function(h){if(!h.id){var s=(h.textContent||"").toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g,"").replace(/[^\w぀-ヿ一-鿿]+/g,"-").replace(/^-+|-+$/g,"").slice(0,60)||"section";
      var b=s,n=2;while(used[s]||d.getElementById(s))s=b+"-"+(n++);h.id=s}used[h.id]=1;
    var c=el("button",{type:"button","class":"vp-hl","aria-label":"Copy link to this section"},"#");h.appendChild(c);
    c.addEventListener("click",function(){var u=location.origin+location.pathname+"#"+h.id;history.replaceState(null,"","#"+h.id);
      if(navigator.clipboard)navigator.clipboard.writeText(u).then(function(){toast("Link copied")},function(){toast("Link in address bar")});else toast("Link in address bar")})});
  var h2=["H2","H3","H4"].map(function(t){return hs.filter(function(h){return h.tagName===t})}).sort(function(x,y){return y.length-x.length})[0];
  if(h2.length>=4){var tc2=el("details",{"class":"vp-toc"});tc2.appendChild(el("summary",null,"Contents · "+h2.length+" sections"));var ol=el("ol");
    h2.forEach(function(h){var li=el("li"),a=el("a",{href:"#"+h.id});a.textContent=h.textContent.replace(/#$/,"").trim();li.appendChild(a);ol.appendChild(li)});
    tc2.appendChild(ol);if(innerWidth>900)tc2.open=true;pr.insertBefore(tc2,h2[0])}
  pr.appendChild(el("p",{"class":"vp-eot","aria-hidden":"true"},"END OF TRANSMISSION"));
  if(w.HTMLDialogElement){var lb=el("dialog",{"class":"vp-lb","aria-label":"Image viewer"}),li=el("img",{alt:""}),cap=el("p"),x=el("button",{type:"button","aria-label":"Close image"},"✕"),from;
    lb.appendChild(li);lb.appendChild(cap);lb.appendChild(x);d.body.appendChild(lb);
    x.addEventListener("click",function(){lb.close()});lb.addEventListener("click",function(e){if(e.target===lb)lb.close()});
    lb.addEventListener("close",function(){if(from)from.focus()});
    $$("img",pr).forEach(function(i){if(i.closest("a,button,.vp-toc")||(i.naturalWidth&&i.naturalWidth<200)||i.width<160&&i.complete)return;
      i.classList.add("vp-zoom");i.tabIndex=0;i.setAttribute("role","button");i.setAttribute("aria-label","View image larger"+(i.alt?": "+i.alt:""));
      function open(){from=i;li.src=i.currentSrc||i.src;li.alt=i.alt;var f=i.closest("figure"),fc=f&&f.querySelector("figcaption");cap.textContent=fc?fc.textContent:(i.alt||"");cap.hidden=!cap.textContent;lb.showModal()}
      i.addEventListener("click",open);i.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();open()}})})}
}

/* ---- writing index 63-68 ---- */
var bl=$(".bl"),q=null;
if(bl&&$(".bl-grid",bl)){var items=$$(".bl-item",bl),cnt=$(".bl-count",bl),bar=$(".bl-bar",bl)||$(".bl-grid",bl);
  var box=el("label",{"class":"vp-srch"},'<span aria-hidden="true">&gt;</span><span class="vh">Search stories</span>');q=el("input",{type:"search",placeholder:"Search stories",autocomplete:"off",enterkeyhint:"search"});box.appendChild(q);
  bar.parentNode.insertBefore(box,bar);
  var none=el("p",{"class":"vp-none",hidden:""},'No stories match. <button type="button">Clear search</button>');$(".bl-grid",bl).after(none);
  items.forEach(function(it){it._t=(it.textContent||"").toLowerCase()});
  function run(){var v=q.value.trim().toLowerCase(),n=0;items.forEach(function(it){var off=v&&it._t.indexOf(v)<0;it.classList.toggle("vp-q",!!off);if(!off&&!it.hidden)n++});
    none.hidden=!(v&&!n);if(cnt&&v)cnt.textContent=n+(n===1?" story":" stories")+" matching";
    else if(cnt){cnt.textContent=items.filter(function(i){return !i.hidden}).length+" stories"}}
  q.addEventListener("input",run);$("button",none).addEventListener("click",function(){q.value="";run();q.focus()});
  $$(".bl-chip",bl).forEach(function(c){c.addEventListener("click",function(){setTimeout(run,0)})})}
/* 67 tilt */
if(matchMedia("(hover:hover) and (pointer:fine)").matches)$$(".bl-item,.entries .entry").forEach(function(c){
  c.addEventListener("pointermove",function(e){if(rm())return;var b=c.getBoundingClientRect(),x=(e.clientX-b.left)/b.width-.5,y=(e.clientY-b.top)/b.height-.5;
    c.classList.add("vp-tilt");c.style.transform="perspective(900px) rotateX("+(-y*5).toFixed(2)+"deg) rotateY("+(x*6).toFixed(2)+"deg) translateZ(0)"});
  c.addEventListener("pointerleave",function(){c.style.transform=""})});

/* ---- footer 69,70,71,73 ---- */
var col=$(".colophon");
if(col&&w.Intl){var ck=el("span",{"class":"vp-clock",title:"Local time in Chicago"},'<span class="vp-sig" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span>CHI <time></time></span>'),tm=$("time",ck);
  var fmt=new Intl.DateTimeFormat("en-US",{timeZone:"America/Chicago",hour:"2-digit",minute:"2-digit"});
  function clk(){tm.textContent=fmt.format(new Date())}clk();setInterval(clk,30000);col.appendChild(ck);
  col.appendChild(el("span",{"class":"vp-kh"},"Press <kbd>?</kbd> for shortcuts"))}
$$('.site-foot a[href^="mailto:"]').forEach(function(a){if(!navigator.clipboard)return;var b=el("button",{type:"button","class":"vp-copy","aria-label":"Copy email address"},"Copy");a.after(b);
  b.addEventListener("click",function(){navigator.clipboard.writeText(a.href.replace("mailto:","")).then(function(){toast("Email copied")})})});
$$("form.signup").forEach(function(f){f.addEventListener("submit",function(){var b=$('button[type="submit"],button:not([type])',f);if(b){b.dataset.t=b.textContent;b.textContent="Transmitting…";f.setAttribute("aria-busy","true")}})});
w.addEventListener("pageshow",function(){$$("form.signup[aria-busy]").forEach(function(f){var b=$("button[data-t]",f);if(b)b.textContent=b.dataset.t;f.removeAttribute("aria-busy")})});
/* 78 */
w.addEventListener("offline",function(){toast("Signal lost · you are offline")});w.addEventListener("online",function(){toast("Signal restored")});

/* ---- palette, help, shortcuts 22-27,68 ---- */
var GO={h:"/",a:"/about-van-paugam",b:"/somehow-city-pop-book",w:"/blog",p:"/podcast",m:"/mixes",v:"/buy-vinyl",c:"/contact"};
var pal,help,pin,plist,sel=0,rows=[];
function cmds(){var L=[{t:"Home",s:"/",u:"/"}],seen={"/":1};
  $$(".site-nav>a").forEach(function(a){if(a.getAttribute("aria-label")||a.origin!==location.origin||seen[a.pathname])return;seen[a.pathname]=1;L.push({t:a.textContent.trim(),s:a.dataset.jp||a.pathname,u:a.getAttribute("href")})});
  [["What is City Pop?","/what-is-city-pop"],["Media kit","/media-kit/"],["Contact & booking","/contact"]].forEach(function(x){if(!seen[x[1]]){seen[x[1]]=1;L.push({t:x[0],s:x[1],u:x[1]})}});
  var ks=$(".nav-ks");if(ks)L.push({t:"Back the book on Kickstarter",s:"↗ external",u:ks.href,x:1});
  L.push({t:"Switch light / dark",s:"theme",f:toggleTheme});L.push({t:"Back to top",s:"scroll",f:function(){w.scrollTo({top:0})}});
  L.push({t:"Keyboard shortcuts",s:"?",f:showHelp});return L}
function build(){pal=el("dialog",{"class":"vp-pal","aria-label":"Jump to"});
  pal.innerHTML='<div class="vp-pal-in"><b aria-hidden="true">&gt;</b><input type="text" role="combobox" aria-expanded="true" aria-controls="vp-pl" aria-autocomplete="list" placeholder="Jump to…" aria-label="Search pages and actions"></div><ul id="vp-pl" role="listbox"></ul><footer><span><kbd>↑</kbd><kbd>↓</kbd> move</span><span><kbd>↵</kbd> open</span><span><kbd>esc</kbd> close</span></footer>';
  d.body.appendChild(pal);pin=$("input",pal);plist=$("ul",pal);var all=cmds();
  function draw(){var v=pin.value.trim().toLowerCase();rows=all.filter(function(c){return !v||(c.t+" "+c.s).toLowerCase().indexOf(v)>=0});sel=Math.min(sel,Math.max(0,rows.length-1));
    plist.innerHTML="";rows.forEach(function(c,i){var li=el("li",{role:"option",id:"vp-o"+i,"aria-selected":i===sel}),a;
      if(c.f){a=el("button",{type:"button",tabindex:"-1"})}else{a=el("a",{href:c.u,tabindex:"-1"});if(c.x){a.target="_blank";a.rel="noopener"}}
      a.innerHTML="<span></span><small></small>";a.firstChild.textContent=c.t;a.lastChild.textContent=c.s;li.appendChild(a);if(i===sel)li.className="sel";
      a.addEventListener("click",function(e){if(c.f){e.preventDefault();pal.close();c.f()}else pal.close()});plist.appendChild(li)});
    if(!rows.length)plist.innerHTML='<li style="padding:.7rem .9rem;color:#7d8c8a">No match</li>';pin.setAttribute("aria-activedescendant",rows.length?"vp-o"+sel:"")}
  pin.addEventListener("input",function(){sel=0;draw()});
  pin.addEventListener("keydown",function(e){if(e.key==="ArrowDown"||e.key==="ArrowUp"){e.preventDefault();sel=(sel+(e.key==="ArrowDown"?1:-1)+rows.length)%Math.max(1,rows.length);draw();var s=$(".sel",plist);if(s)s.scrollIntoView({block:"nearest"})}
    else if(e.key==="Enter"){e.preventDefault();var s2=$(".sel a,.sel button",plist);if(s2)s2.click()}});
  pal.addEventListener("click",function(e){if(e.target===pal)pal.close()});pal._draw=draw}
function openPal(){if(!w.HTMLDialogElement)return;if(!pal)build();if(help&&help.open)help.close();pin.value="";sel=0;pal._draw();if(!pal.open)pal.showModal();pin.focus()}
function showHelp(){if(!w.HTMLDialogElement)return;if(!help){help=el("dialog",{"class":"vp-help","aria-labelledby":"vp-hh"});
  help.innerHTML='<h2 id="vp-hh">Keyboard shortcuts</h2><dl><dt><kbd>Ctrl</kbd>/<kbd>⌘</kbd> <kbd>K</kbd> or <kbd>/</kbd></dt><dd>Jump to any page</dd><dt><kbd>G</kbd> then <kbd>H</kbd></dt><dd>Home</dd><dt><kbd>G</kbd> <kbd>B</kbd></dt><dd>The book</dd><dt><kbd>G</kbd> <kbd>W</kbd></dt><dd>Writing</dd><dt><kbd>G</kbd> <kbd>P</kbd> · <kbd>M</kbd></dt><dd>Podcast · Mixes</dd><dt><kbd>G</kbd> <kbd>V</kbd> · <kbd>C</kbd> · <kbd>A</kbd></dt><dd>Vinyl · Booking · About</dd><dt><kbd>?</kbd></dt><dd>This panel</dd></dl><button type="button">Close</button>';
  d.body.appendChild(help);$("button",help).addEventListener("click",function(){help.close()});help.addEventListener("click",function(e){if(e.target===help)help.close()})}
  if(pal&&pal.open)pal.close();if(!help.open)help.showModal()}
var g=0,kon=[],KON="ArrowUp ArrowUp ArrowDown ArrowDown ArrowLeft ArrowRight ArrowLeft ArrowRight b a";
d.addEventListener("keydown",function(e){
  kon.push(e.key);kon=kon.slice(-10);if(kon.join(" ").toLowerCase()===KON.toLowerCase()){r.classList.toggle("vp-over");toast(r.classList.contains("vp-over")?"Overdrive on":"Overdrive off");kon=[]}
  if((e.metaKey||e.ctrlKey)&&!e.altKey&&(e.key==="k"||e.key==="K")){e.preventDefault();openPal();return}
  if(e.metaKey||e.ctrlKey||e.altKey||typing(e)||d.querySelector("dialog[open]"))return;
  if(e.key==="/"){e.preventDefault();if(q){q.focus();q.scrollIntoView({block:"center"})}else openPal();return}
  if(e.key==="?"){e.preventDefault();showHelp();return}
  var k=(e.key||"").toLowerCase();
  if(g&&GO[k]&&Date.now()-g<1200){g=0;location.href=GO[k];return}
  g=k==="g"?Date.now():0});

/* 13 */
try{console.log("%c VAN PAUGAM %c signal ok · press ? on the site for shortcuts ","background:#3FE0D0;color:#071312;font:700 12px monospace;padding:3px 0","color:#3FE0D0;font:12px monospace")}catch(e){}
})();
