/* /advanced/: prompts by topic. Every prompt opens in place, under its title. Content: bank.js; the demo files a prompt suggests: files.js. */
(()=>{
  'use strict';
  const A=window.ADV, F=window.ADV_FILES, $=id=>document.getElementById(id);
  const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  /* the chosen authority: {{רשות}}, {{צבעים}}, {{לוגו}} are filled from it, every other {{...}} is edited by the person */
  const DEF=[['#1e3f78','ראשי'],['#2f5da8','משני'],['#b4502f','הדגשה']], ROLE=['ראשי','משני','הדגשה'];
  const KIND={'עירייה':'עיריית ','מועצה מקומית':'מועצה מקומית ','מועצה אזורית':'מועצה אזורית '};
  let AU=null;
  const authOf=()=>{ let c=''; try{ c=localStorage.getItem('adv_auth')||''; }catch(_){}
    const row=c&&window.AUTH&&Array.isArray(AUTH.a)?AUTH.a.find(r=>String(r[0])===String(c)):null;
    const b=c&&window.BRAND?BRAND[c]:null, cols=b&&Array.isArray(b.c)&&b.c.length?b.c.slice(0,3).map((h,i)=>[h,ROLE[i]]):null;
    return {code:c, row, name:row?row[1]:'', full:row?(KIND[row[2]]||'')+row[1]:'', brand:!!cols, cols:cols||DEF,
      logo:b&&b.l?new URL(b.l,'https://www.romanai.net/advanced/files/').href:''}; };
  const VAL={
    'רשות':a=>a.full||'[שם הרשות]',
    'צבעים':a=>a.cols.map(c=>`  - ${c[1]}: ${c[0]}`).join('\n')+(a.brand?'':'\n  (אלה צבעי ברירת מחדל, כי '+(a.row?'צבעי הלוגו של הרשות עוד לא נאספו':'לא נבחרה רשות')+')'),
    'לוגו':a=>a.logo?`הקובץ בכתובת ${a.logo}`:a.row?`הלוגו הרשמי של ${a.full}, מהאתר של הרשות`:'הלוגו של הרשות'};
  const H=x=>E(x).replace(/\{\{([\s\S]*?)\}\}/g,(_,v)=>VAL[v]?`<span class="au" data-k="${v}">${E(VAL[v](AU))}</span>`:`<mark contenteditable="true" role="textbox" spellcheck="false" aria-label="להחלפה">${v}</mark>`);

  /* every prompt and agent, with its address and the topic it belongs to */
  const SKILL_TIP=['<b>פותחים:</b> ב-<a href="https://m365copilot.com" target="_blank" rel="noopener">Copilot</a>, בחשבון העבודה, לוחצים בתפריט הצד על סוכנים (Agents), ואז על יצירת סוכן (Create agent או New agent).',
    '<b>ממלאים:</b> עוברים ללשונית Configure, ומעתיקים מכאן כל שדה בכפתור שלו.',
    '<b>בודקים:</b> כותבים בחלונית הניסיון דוגמה מומצאת, מתקנים את ההוראות, ולוחצים Create.',
    '<b>אין אצלכם יצירת סוכן?</b> לוחצים כאן על ״העתקה לשיחה רגילה״, ומדביקים בשיחה חדשה ב-Copilot.'];
  const groups=[];
  const add=(part,k,t,note,items,open)=>groups.push({part,k,t,note,items,open});  /* open: the group and its prompts start open (the prompt that builds prompts) */
  const plain=(k,items)=>items.map((i,n)=>({id:`${k}-${n+1}`,t:i[0],x:i[1]}));
  A.parts.forEach(p=>p.groups.forEach(g=>add(p.k,g.k,g.t,g.note,plain(g.k,g.items),!!g.open)));
  const skills=w=>A.skills.filter(s=>s.when===w).map(s=>({id:s.id,t:s.t,who:s.who,s}));
  add('skills','call','סוכנים מוכנים','מעתיקים כל שדה למסך יצירת הסוכן ב-Copilot. אחר כך פותחים את הסוכן ומדביקים חומר.',skills('call'));  /* first and gently blinking (adv.css), so people see it opens */
  add('skills','auto','סוכנים לניסוח ולבדיקה','מתאימים לכל מחלקה: תשובה לתושב, פרטיות, מספרים ועברית פשוטה.',skills('auto'));
  add('skills','new-skill','לבנות סוכן משלכם','',[{id:'skill-builder',t:A.builder.t,x:A.builder.x}]);
  add('skills','copilot-agent','הוראות קצרות לסוכן ראשון','מדביקים בשדה Instructions, מחליפים את מה שמסומן, ובודקים בחלונית הניסיון.',plain('copilot-agent',A.agent));
  add('skills','improve-skill','לשפר, להמיר ולבדוק סוכן','',plain('improve-skill',A.improve));
  A.bonus.forEach(g=>add('bonus',g.k,g.t,'',plain(g.k,g.items)));
  const files=[...F.open,...F.fake];
  AU=authOf();

  /* an agent, field by field as in Copilot's Configure screen, each with its own copy button; the instructions sit in <pre> */
  const cf=(f,he,en,v,note,wide)=>`<div class="cf${wide?' wide':''}"><span class="cf-l">${he}<bdi>${en}</bdi></span><div class="cf-v">${v}${note?`<small>${note}</small>`:''}</div><button type="button" class="copy sec mini" data-f="${f}" aria-label="העתקת ${he}">העתקה</button></div>`;
  const cop=s=>`<div class="cop">`
    +cf('name','שם','Name',`<span class="cf-name">${E(s.t)}</span>`)+cf('desc','תיאור','Description',`<span class="cf-desc">${E(s.desc)}</span>`)
    +cf('ins','הוראות','Instructions',`<div class="box"><pre>${H(s.body)}</pre></div>`,'',1)
    +(s.k?cf('k','אתרים','Knowledge',`<ul class="cf-k">${s.k.map(u=>`<li dir="auto">${H(u)}</li>`).join('')}</ul>`,'לא חובה. מוסיפים כל כתובת בנפרד, עד 4. במקום המסומן כותבים את אתר הרשות.'):'')
    +(s.sp?cf('sp','פתיחים לשיחה','Starter prompts',`<ol class="cf-sp">${s.sp.map(x=>`<li>${H(x)}</li>`).join('')}</ol>`,'כל שורה בשדה משלה.'):'')+'</div>';

  /* which demo files fit a prompt: the ones that name it, else the ones of its topic */
  function filesOf(g,i){
    const named=files.filter(f=>f.use.includes(i.id)), more=(i.s?F.skill[i.id]:F.group[g.k])||[];
    const out=(named.length?named:more.map(k=>files.find(f=>f.id===k))).slice(0,3).map(f=>[`files/${f.f}`,f.name,f.t,f.src]);
    if(i.id==='report-hotline-week'){ const f=F.city[0]; out.push([f.href,f.name,`${f.dept}: ${f.topic}`]); }
    return out;
  }
  function inside(g,i){
    const dl=filesOf(g,i);
    return `${i.s?cop(i.s):`<div class="box"><pre>${H(i.x)}</pre></div>`}
      <div class="btns">${i.s?'<button type="button" class="copy" data-f="ins">העתקת ההוראות</button><button type="button" class="copy sec" data-m="chat">העתקה לשיחה רגילה</button>':'<button type="button" class="copy">העתקה</button>'}</div>
      ${dl.length?`<p class="ff">קובץ לתרגול: ${dl.map(d=>`<a href="${d[0]}" download="${E(d[1])}">${E(d[2])}</a> (${d[3]?`מקור: <a href="${E(d[3][1])}" target="_blank" rel="noopener">${E(d[3][0])}</a>`:'פיקטיבי'})`).join(' · ')}</p>`:''}`;
  }
  const row=(g,i)=>`<details class="p" id="${i.id}"${g.open?' open':''}><summary><span>${E(i.t)}${i.who?` <small>${E(i.who)}</small>`:''}</span></summary><div class="pin">${inside(g,i)}</div></details>`;
  const group=g=>{ const n=g.items.length, w=g.k==='auto'||g.k==='call'?'סוכנים':'פרומפטים'; return `<details class="g" id="${g.k}"${g.open?' open':''}><summary>${E(g.t)}<small>${n===1?'פרומפט אחד':`${n} ${w}`}</small></summary>${g.note?`<p class="note">${E(g.note)}</p>`:''}${g.items.map(i=>row(g,i)).join('')}</details>`; };
  const of=k=>groups.filter(g=>g.part===k).map(group).join('');
  const tip=t=>`<details class="tip"><summary>איפה מדביקים?</summary>${t.map(x=>`<p>${x}</p>`).join('')}</details>`;

  $('parts').innerHTML=A.parts.map(p=>`<section id="${p.k}"><h2>${E(p.t)}${p.sub?`<small class="sub">${E(p.sub)}</small>`:''}</h2><p class="sl">${E(p.lead)}</p>${tip(p.tip)}${of(p.k)}${p.k==='data'?'<p class="more">רוצים עוד? <a href="../data/excel-prompts/">בנק של 132 פרומפטים לאקסל</a></p>':''}</section>`).join('');
  $('skillsl').innerHTML=tip(SKILL_TIP)+of('skills'); $('bonusl').innerHTML=of('bonus');

  /* the bar above the prompts: for which authority they are filled, its colours, and a way to change it */
  const st=document.createElement('style');
  st.textContent='.au{background:var(--blue-tint,#e4ebf7);color:var(--navy,#1e3f78);border-radius:3px;padding:0 2px}h2 small.sub{display:block;font-size:.62em;font-weight:400;color:var(--ink-muted);margin-top:2px}'
    +'.authbar{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:16px 0 0;padding:10px 14px;border:1.5px solid var(--line,#c5d3ec);border-radius:8px;background:var(--surface-card,#fff);font-size:17px}'
    +'.authbar .sw{display:inline-flex;gap:4px}.authbar .sw i{width:20px;height:20px;border-radius:4px;border:1px solid rgba(0,0,0,.15)}'
    +'.authbar button{font:inherit;font-weight:700;color:var(--blue,#2f5da8);background:none;border:0;text-decoration:underline;cursor:pointer;min-height:44px;padding:0 4px}'
    +'.authbar small{flex-basis:100%;color:var(--ink-muted);font-size:15px}.authbar input{font:inherit;min-height:44px;padding:4px 10px;border:1.5px solid var(--line,#c5d3ec);border-radius:4px;width:100%;max-width:320px}';
  document.head.append(st);
  const bar=document.createElement('div'); bar.className='authbar'; bar.id='authbar'; bar.setAttribute('aria-live','polite');
  $('prompts').before(bar);
  const drawBar=()=>{ const a=AU;
    bar.innerHTML=`<span>הפרומפטים מותאמים ל: <b>${a.full?E(a.full):'עוד לא נבחרה רשות'}</b></span><span class="sw" aria-hidden="true">${a.cols.map(c=>`<i style="background:${E(c[0])}" title="${E(c[1])} ${E(c[0])}"></i>`).join('')}</span><button type="button" id="auth-change">${a.full?'שינוי':'בחירת רשות'}</button>`
      +(a.brand?'':`<small>${a.code&&!a.row?'טוען את רשימת הרשויות…':a.row?'הצבעים של הרשות עוד לא נאספו, ולכן הפרומפטים משתמשים בצבעי האתר (כחול כהה, כחול וחום).':'בלי רשות, השם נשאר [שם הרשות] והצבעים הם צבעי האתר (כחול כהה, כחול וחום).'}</small>`); };
  const refresh=()=>{ AU=authOf(); drawBar(); document.querySelectorAll('.au').forEach(e=>{ e.textContent=VAL[e.dataset.k](AU); }); };
  /* authorities.js and brand.js load only when needed */
  const load=src=>new Promise(r=>{ const s=document.createElement('script'); s.src=src; s.onload=s.onerror=()=>r(); document.head.append(s); });
  const need=()=>Promise.all([window.AUTH?0:load('files/authorities.js?v=5'),window.BRAND?0:load('files/brand.js?v=1')]);
  drawBar();
  if(AU.code) need().then(refresh);
  window.addEventListener('adv-auth',()=>need().then(refresh));
  window.addEventListener('storage',e=>{ if(e.key==='adv_auth') need().then(refresh); });
  /* "שינוי": the page's own picker if there is one, else a small search box */
  bar.addEventListener('click',e=>{ if(!e.target.closest('#auth-change')) return;
    if(window.AdvPick){ AdvPick.change(); return; }
    const pk=$('auth-picker'); if(pk){ pk.scrollIntoView({behavior:'smooth',block:'center'}); const f=[...pk.querySelectorAll('input,select,button,a[href]')].find(x=>x.offsetParent); if(f) f.focus({preventScroll:true}); return; }
    if($('auth-q')){ $('auth-q').focus(); return; }
    need().then(()=>{ if(!window.AUTH||!Array.isArray(AUTH.a)) return;
      const w=document.createElement('label'); w.style.cssText='flex-basis:100%';
      w.innerHTML=`<span class="vh" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">חיפוש רשות</span><input id="auth-q" list="auth-l" placeholder="הקלידו שם של רשות" autocomplete="off"><datalist id="auth-l">${AUTH.a.map(r=>`<option value="${E(r[1])}">`).join('')}</datalist>`;
      bar.append(w); const q=$('auth-q'); q.focus();
      q.addEventListener('change',()=>{ const r=AUTH.a.find(x=>x[1]===q.value.trim()); if(!r) return;
        try{ localStorage.setItem('adv_auth',String(r[0])); }catch(_){}
        window.dispatchEvent(new CustomEvent('adv-auth',{detail:{code:String(r[0])}})); });
    });
  });

  /* #dashboard opens a topic, #deck-1 or #toshav-clear opens one prompt inside its topic */
  const go=()=>{ const el=$(decodeURIComponent(location.hash.slice(1))); if(!el) return;
    for(let d=el;d;d=d.parentElement) if(d.matches('details')) d.open=true; el.scrollIntoView(); };
  window.addEventListener('hashchange',go); go();

  let tm; const toast=t=>{ const e=$('toast'); e.textContent=t; e.classList.add('on'); clearTimeout(tm); tm=setTimeout(()=>e.classList.remove('on'),1800); };
  const put=async t=>{ try{ await navigator.clipboard.writeText(t); return true; }catch(_){ const a=document.createElement('textarea'); a.value=t; a.style.cssText='position:fixed;opacity:0'; document.body.append(a); a.select(); let ok=false; try{ ok=document.execCommand('copy'); }catch(_){} a.remove(); return ok; } };
  /* one field of the agent */
  const field=b=>{ const pin=b.closest('.pin'), q=x=>{ const e=pin.querySelector(x); return e?e.textContent.trim():''; }, li=x=>[...pin.querySelectorAll(x+' li')].map(l=>l.textContent.trim());
    const v={name:q('.cf-name'),desc:q('.cf-desc'),ins:q('pre'),k:li('.cf-k').join('\n'),sp:li('.cf-sp').join('\n')};
    return v[b.dataset.f]||''; };
  document.addEventListener('click',async e=>{
    const b=e.target.closest('.copy'); if(!b) return;
    const t=b.dataset.f?field(b):(b.dataset.m==='chat'?'עבוד בשיחה הזאת לפי ההוראות הבאות. אשר במשפט אחד, וחכה לבקשה שלי.\n\n':'')+b.closest('.pin').querySelector('pre').textContent;
    const ok=await put(t); toast(ok?(b.dataset.f?'הועתק. עכשיו מדביקים בשדה המתאים':'הועתק. עכשיו מדביקים בצ׳אט'):'ההעתקה נחסמה. סמנו את הטקסט והעתיקו ידנית');
    if(!ok) return; const o=b.dataset.o||(b.dataset.o=b.textContent); b.textContent='הועתק ✓'; b.classList.add('ok');
    setTimeout(()=>{ b.textContent=o; b.classList.remove('ok'); },1600);
  });
  document.addEventListener('paste',e=>{ if(!e.target.closest||!e.target.closest('mark')) return; e.preventDefault(); document.execCommand('insertText',false,(e.clipboardData.getData('text/plain')||'').replace(/\r/g,'')); });
  document.addEventListener('keydown',e=>{ if(e.key==='Enter'&&e.target.closest&&e.target.closest('mark')){ e.preventDefault(); e.target.blur(); } });
})();
