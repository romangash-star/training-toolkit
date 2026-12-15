/* /advanced/ main page: "מאיזו רשות אתם?" under the title. A search box until an authority is chosen, then a small chip
   "הרשות שלי: X · שינוי". The list is files/authorities.js (the open-data store, loaded only when needed); the choice is kept in
   localStorage 'adv_auth', the same key as the files page, and the page is told with the event 'adv-auth' (app.js fills the prompts).
   The open-data card is NOT opened here (Roman, 15.12): the big "בחירת רשות" button only takes the chosen authority along to files/#code. */
(()=>{
  'use strict';
  const $=id=>document.getElementById(id), KEY='adv_auth';
  const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

  const box=$('auth-picker'), q=$('auth-q'), list=$('auth-list'), ask=box&&box.querySelector('.mine-ask'), chip=box&&box.querySelector('.mine-chip');
  if(!box||!q||!ask||!chip) return;
  const say=t=>{ $('auth-say').textContent=t; };

  /* load a script once */
  const got={};
  const load=src=>got[src]||(got[src]=new Promise((ok,no)=>{ const s=document.createElement('script'); s.src=src; s.onload=ok; s.onerror=no; document.body.appendChild(s); }));
  let ready, ALL=[];
  const ensure=()=>ready||(ready=load('files/authorities.js?v=5').then(()=>{
    if(!window.AUTH||!AUTH.a) throw new Error('no AUTH');
    ALL=AUTH.a.map(a=>({a,z:' '+Z(String(a[1]))}));
  }));

  /* the same spelling rules as the files page: quotes, dashes, double letters, "עיריית" in front */
  const Z=s=>s.replace(/["'׳״.()]/g,'').replace(/[-־–]/g,' ').replace(/יי/g,'י').replace(/וו/g,'ו').replace(/\s+/g,' ').trim();
  const clean=s=>Z(s.replace(/^\s*(עיריית|עירית|עירייה|מועצה מקומית|מועצה אזורית|מועצת|מ\.?א\.?|מ\.?מ\.?)\s+/,''));
  function match(v){
    const z=clean(v); if(!z) return [];
    const start=ALL.filter(x=>x.z.startsWith(' '+z)), word=ALL.filter(x=>!x.z.startsWith(' '+z)&&x.z.includes(' '+z)), any=ALL.filter(x=>!x.z.includes(' '+z)&&x.z.includes(z));
    return [...start,...word,...any].slice(0,8).map(x=>x.a);
  }

  /* the combobox: typing shows up to 8 authorities; arrows move, Enter chooses, Escape closes */
  let hits=[], act=-1, cur=null;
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
  const fail=()=>say('לא הצלחנו לטעון את רשימת הרשויות. אפשר לבחור ברשימה המלאה.');
  q.addEventListener('focus',()=>ensure().then(()=>q.value.trim()&&draw()).catch(fail));
  q.addEventListener('input',()=>ensure().then(draw).catch(fail));
  q.addEventListener('keydown',e=>{
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){ e.preventDefault(); if(list.hidden){ ensure().then(draw); return; } if(!hits.length) return; act=(act+(e.key==='ArrowDown'?1:-1)+hits.length)%hits.length; mark(); }
    else if(e.key==='Enter'){ if(!list.hidden&&hits[act]){ e.preventDefault(); choose(hits[act]); } }
    else if(e.key==='Escape'){ if(!list.hidden){ e.preventDefault(); close(); } else if(cur){ e.preventDefault(); show(cur,true); } }
  });
  q.addEventListener('blur',()=>setTimeout(close,150));
  list.addEventListener('mousedown',e=>e.preventDefault());
  list.addEventListener('click',e=>{ const li=e.target.closest('[data-i]'); if(li) choose(hits[+li.dataset.i]); });

  /* the chip; the big button of the open-data section takes the choice along (it opens nothing by itself) */
  const odAll=$('od-all');
  function show(a, moved){
    cur=a; $('mine-name').textContent=a[1];
    ask.hidden=true; chip.hidden=false; box.classList.add('has');
    if(odAll) odAll.href='files/#'+encodeURIComponent(String(a[0]));
    if(moved){ say('נבחרה '+a[1]); $('mine-change').focus(); }
  }
  function choose(a){
    try{ localStorage.setItem(KEY,String(a[0])); }catch(_){}
    q.value=''; close(); show(a,true);
    window.dispatchEvent(new Event('adv-auth'));
  }
  $('mine-change').addEventListener('click',()=>{ chip.hidden=true; ask.hidden=false; box.classList.remove('has'); q.value=''; q.focus(); });
  window.AdvPick={change:()=>{ box.scrollIntoView({behavior:'smooth',block:'center'}); $('mine-change').click(); }};

  /* a choice from a former visit (here or on the files page): only the chip */
  let saved=null; try{ saved=localStorage.getItem(KEY); }catch(_){}
  if(saved) ensure().then(()=>{ const a=AUTH.a.find(x=>String(x[0])===saved); if(a) show(a,false); }).catch(()=>{});
  window.addEventListener('storage',e=>{ if(e.key!==KEY) return; ensure().then(()=>{ const a=AUTH.a.find(x=>String(x[0])===e.newValue); if(a) show(a,false); }).catch(()=>{}); });
})();
