/* /advanced/ main page: choose an authority (open data from files/authorities.js, loaded only when needed),
   remember it in localStorage 'adv_auth' and tell the page with the event 'adv-auth'; and town strips between the topics. */
(()=>{
  'use strict';
  const $=id=>document.getElementById(id), KEY='adv_auth';
  const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const N=n=>Number(n).toLocaleString('he-IL');

  /* a town strip between the topics of the prompts (the topics are drawn by app.js, before this file) */
  document.querySelectorAll('#parts>section+section').forEach((s,i)=>{ const d=document.createElement('div'); d.dataset.scene='strip'; d.dataset.seed=String(11+i*5); s.before(d); });

  const box=$('auth-picker'), q=$('auth-q'), list=$('auth-list'), card=$('auth-card');
  if(!box||!q) return;

  /* load a script once; a missing optional file is fine */
  const got={};
  const load=src=>got[src]||(got[src]=new Promise((ok,no)=>{ const s=document.createElement('script'); s.src=src; s.onload=ok; s.onerror=no; document.body.appendChild(s); }));
  let ready;
  const ensure=()=>ready||(ready=Promise.all([load('files/authorities.js?v=5'),load('files/brand.js?v=1').catch(()=>{}),load('files/kinds.js?v=1').catch(()=>{})]).then(()=>{
    if(!window.AUTH||!AUTH.a) throw new Error('no AUTH');
    ALL=AUTH.a.map(a=>({a,z:' '+Z(String(a[1]))}));
  }));
  let ALL=[];

  /* the same spelling rules as the files page: quotes, dashes, double letters, "עיריית" in front */
  const Z=s=>s.replace(/["'׳״.()]/g,'').replace(/[-־–]/g,' ').replace(/יי/g,'י').replace(/וו/g,'ו').replace(/\s+/g,' ').trim();
  const clean=s=>Z(s.replace(/^\s*(עיריית|עירית|עירייה|מועצה מקומית|מועצה אזורית|מועצת|מ\.?א\.?|מ\.?מ\.?)\s+/,''));
  function match(v){
    const z=clean(v); if(!z) return [];
    const start=ALL.filter(x=>x.z.startsWith(' '+z)), word=ALL.filter(x=>!x.z.startsWith(' '+z)&&x.z.includes(' '+z)), any=ALL.filter(x=>!x.z.includes(' '+z)&&x.z.includes(z));
    return [...start,...word,...any].slice(0,8).map(x=>x.a);
  }

  /* the combobox: typing shows up to 8 authorities; arrows move, Enter chooses, Escape closes */
  let hits=[], act=-1;
  function draw(){
    hits=match(q.value); act=hits.length?0:-1;
    if(!q.value.trim()){ close(); return; }
    list.innerHTML=hits.length?hits.map((a,i)=>`<li role="option" id="ao-${i}" data-i="${i}"${i===act?' aria-selected="true"':''}><b>${E(a[1])}</b><small>${E(a[2])} · ${E(a[3])}</small></li>`).join('')
      :'<li class="none" role="option" aria-disabled="true">לא נמצאה רשות בשם הזה</li>';
    list.hidden=false; q.setAttribute('aria-expanded','true'); mark();
  }
  function mark(){ [...list.querySelectorAll('[data-i]')].forEach(li=>li.setAttribute('aria-selected',String(+li.dataset.i===act)));
    if(act>=0){ q.setAttribute('aria-activedescendant','ao-'+act); const li=$('ao-'+act); li&&li.scrollIntoView({block:'nearest'}); } else q.removeAttribute('aria-activedescendant'); }
  function close(){ list.hidden=true; q.setAttribute('aria-expanded','false'); q.removeAttribute('aria-activedescendant'); }
  q.addEventListener('focus',()=>ensure().then(()=>q.value.trim()&&!card.dataset.code&&draw()).catch(fail));
  q.addEventListener('input',()=>ensure().then(draw).catch(fail));
  q.addEventListener('keydown',e=>{
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){ e.preventDefault(); if(list.hidden){ ensure().then(draw); return; } if(!hits.length) return; act=(act+(e.key==='ArrowDown'?1:-1)+hits.length)%hits.length; mark(); }
    else if(e.key==='Enter'){ if(!list.hidden&&hits[act]){ e.preventDefault(); choose(hits[act]); } }
    else if(e.key==='Escape'){ if(!list.hidden){ e.preventDefault(); close(); } }
  });
  q.addEventListener('blur',()=>setTimeout(close,150));
  list.addEventListener('mousedown',e=>e.preventDefault());
  list.addEventListener('click',e=>{ const li=e.target.closest('[data-i]'); if(li) choose(hits[+li.dataset.i]); });
  function fail(){ $('auth-say').textContent='לא הצלחנו לטעון את רשימת הרשויות. אפשר לבחור ברשימה המלאה.'; }

  function choose(a){
    try{ localStorage.setItem(KEY,String(a[0])); }catch(_){}
    q.value=a[1]; close(); show(a, true);
    window.dispatchEvent(new Event('adv-auth'));
  }

  /* file kinds: kinds.js of the files page when it is there, else Excel / PDF / link */
  const ICON={xlsx:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 2h10l4 4v16H5z" fill="#2E7D4F"/><path d="M8 10h8v8H8zM8 14h8M12 10v8" fill="none" stroke="#fff" stroke-width="1.4"/></svg>',
    pdf:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 2h10l4 4v16H5z" fill="#A8362D"/><path d="M8 11h8M8 14h8M8 17h5" stroke="#fff" stroke-width="1.6"/></svg>',
    link:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14l4-4M9 7l2-2a4 4 0 0 1 6 6l-2 2M15 17l-2 2a4 4 0 0 1-6-6l2-2" fill="none" stroke="#2F5DA8" stroke-width="2.2" stroke-linecap="round"/></svg>'};
  const LABEL={xlsx:'Excel',pdf:'PDF',link:'קישור'};
  function kindOf(f){
    const K=window.KIND;
    if(K&&typeof K.of==='function'){ try{ const k=K.of(f); if(k!=null){ const ic=typeof K.icon==='function'?K.icon(k):''; const lb=typeof K.label==='function'?K.label(k):String(k);
      if(ic) return {icon:/^\s*</.test(ic)?ic:`<span class="ki">${E(ic)}</span>`,label:lb}; } }catch(_){}
    }
    const k=/pdf/i.test(f.kind||'')||/\.pdf$/i.test(f.url||'')?'pdf':/^http/.test(f.url||'')&&!/\.(xlsx?|csv)$/i.test(f.url)?'link':'xlsx';
    return {icon:ICON[k],label:LABEL[k]};
  }

  function show(a, moved){
    const T=AUTH.t||[], rows=a[5]||[], own=a[6]||[], code=String(a[0]);
    const B=(window.BRAND||{})[code]||null, cols=B&&Array.isArray(B.c)?B.c.filter(x=>/^#[0-9a-f]{3,8}$/i.test(x)).slice(0,5):[];
    const topics=[...own.slice(0,2).map(x=>({t:x[0],kind:x[1],url:/^http/.test(x[2])?x[2]:`files/r/${code}/${x[2]}`,name:x[2],own:1})),
      ...T.map((t,i)=>rows[i]?{t:t[2],kind:'Excel',url:`files/r/${code}/${t[0]}.xlsx`,name:t[0]+'.xlsx',group:t[1]}:null).filter(Boolean)];
    const seen=new Set(), pick=[];
    topics.forEach(f=>{ if(pick.length<5&&(f.own||!seen.has(f.group))){ pick.push(f); f.group&&seen.add(f.group); } });
    topics.forEach(f=>{ if(pick.length<5&&!pick.includes(f)) pick.push(f); });
    const n=rows.filter(x=>x>0).length+own.length;
    const logo=B&&B.l?'files/'+String(B.l).replace(/^\.?\//,''):'';
    const ext=(logo.match(/\.(png|svg|jpe?g|webp|gif)$/i)||['.png'])[0];
    card.dataset.code=code;
    card.innerHTML=`<div data-scene="corner"></div>
      <div class="ac-head">${logo?`<img class="ac-logo" src="${E(logo)}" alt="הסמל של ${E(a[1])}" width="64" height="64">`:`<span class="ac-logo ac-ini"${cols[0]?` style="background:${cols[0]}"`:''} aria-hidden="true">${E(String(a[1]).trim()[0]||'')}</span>`}
        <div><h3 tabindex="-1">${E(a[1])}</h3><p>${E(a[2])} · מחוז ${E(a[3])} · ${N(a[4])} תושבים</p></div></div>
      <p class="ac-n"><b>${n} קבצים</b> על ${E(a[1])}, מוכנים להורדה. למשל:</p>
      <ul class="ac-top">${pick.map(f=>{ const k=kindOf(f); return `<li><span class="ac-ic" title="${E(k.label)}">${k.icon}</span><span>${E(f.t)}</span></li>`; }).join('')}</ul>
      <p class="ac-col">${cols.length?`<span class="sws" aria-label="צבעי הרשות">${cols.map(c=>`<i style="background:${c}"></i>`).join('')}</span>`:''}<span>הפרומפטים למטה מותאמים לרשות הזו</span></p>
      <div class="ac-btns"><a class="ac-go" href="files/#${encodeURIComponent(code)}">לכל הקבצים של ${E(a[1])}</a>${logo?`<a class="ac-sec" href="${E(logo)}" download="${E('לוגו '+a[1]+ext)}">הורדת הלוגו</a>`:''}<button type="button" class="ac-sec" id="auth-change">רשות אחרת</button></div>`;
    card.hidden=false; box.classList.add('has');
    $('auth-say').textContent=moved?`נבחרה ${a[1]}`:'';
    window.AdvScene&&AdvScene.render(card);
    $('auth-change').addEventListener('click',()=>{ q.value=''; q.focus(); });
    if(moved) card.querySelector('h3').focus({preventScroll:true});
  }

  /* the choice from a former visit */
  let saved=null; try{ saved=localStorage.getItem(KEY); }catch(_){}
  if(saved) ensure().then(()=>{ const a=AUTH.a.find(x=>String(x[0])===saved); if(a){ q.value=a[1]; show(a,false); } }).catch(()=>{});
  /* load the list a little before the section is on screen */
  else if('IntersectionObserver' in window){ const io=new IntersectionObserver(es=>{ if(es.some(e=>e.isIntersecting)){ io.disconnect(); ensure().catch(()=>{}); } },{rootMargin:'300px'}); io.observe(box); }
})();
