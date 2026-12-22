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

  /* every prompt and skill, with its address and the topic it belongs to */
  const SKILL_TIP=['<b>ב-Gemini, חשבון פרטי (18+):</b> בתפריט הצד Customize, ואז Skills ו-Create. ממלאים שם, תיאור והוראות. בשיחה מקלידים / ובוחרים את הסקיל.',
    '<b>ב-Gemini, חשבון עבודה:</b> אם אין Skills, יוצרים Gem ומדביקים בו את אותן הוראות.',
    '<b>ב-Copilot (גם בגרסה החינמית, בחשבון העבודה):</b> בתפריט הצד Agents, ואז Create agent (או New agent), ואז Configure. מתחת לכל סקיל יש שדה אחר שדה: Name, Description, Instructions, אתרים ל-Knowledge (עד 4) ו-Starter prompts. מעתיקים כל שדה בכפתור שלו, ובודקים בצד ימין לפני Create.',
    '<b>ב-Gemini, Gem:</b> Explore Gems, ואז New Gem. מעתיקים את Name ואת Instructions.'];
  const groups=[];
  const add=(part,k,t,note,items,open)=>groups.push({part,k,t,note,items,open});  /* open: the group and its prompts start open (the prompt that builds prompts) */
  const plain=(k,items)=>items.map((i,n)=>({id:`${k}-${n+1}`,t:i[0],x:i[1]}));
  A.parts.forEach(p=>p.groups.forEach(g=>add(p.k,g.k,g.t,g.note,plain(g.k,g.items),!!g.open)));
  const skills=w=>A.skills.filter(s=>s.when===w).map(s=>({id:s.id,t:s.t,who:s.who,s}));
  add('skills','call','סקילים שימושיים','מקלידים / ואת השם, ומצרפים את החומר.',skills('call'));  /* first and gently blinking (adv.css), so people see it opens */
  add('skills','new-skill','יצירת סקיל ראשון','',[{id:'skill-builder',t:A.builder.t,x:A.builder.x}]);
  add('skills','copilot-agent','הוראות לסוכן ב-Copilot','ב-Copilot בוחרים New agent, ואז Configure, ומדביקים בשדה Instructions. מחליפים את מה שמסומן לפי המשימה שלכם, ובודקים ב-Try it.',plain('copilot-agent',A.agent));
  add('skills','auto','סקילים שנדלקים לבד','Gemini קורא את התיאור, ומפעיל את הסקיל כשהוא מתאים לבקשה. אם הוא לא נדלק, מפעילים עם /.',skills('auto'));
  add('skills','improve-skill','לשפר, להמיר ולבדוק סקיל','',plain('improve-skill',A.improve));
  A.bonus.forEach(g=>add('bonus',g.k,g.t,'',plain(g.k,g.items)));
  const files=[...F.open,...F.fake];
  AU=authOf();

  /* the skill box: name, description, and the instructions in their own span, so the Copilot fields below can copy just them */
  const full=s=>`${H(`שם: ${s.id}\nתיאור: ${s.desc}\n\nהוראות:\n`)}<span class="ins">${H(s.body)}</span>`;
  /* the fields of a Copilot agent (Microsoft calls it an agent, the training calls it a skill), each with its own copy button */
  const cf=(f,lab,v,note)=>`<div class="cf"><span class="cf-l" dir="ltr">${lab}</span><div class="cf-v">${v}${note?`<small>${note}</small>`:''}</div><button type="button" class="copy sec mini" data-f="${f}" aria-label="העתקת ${lab}">העתקה</button></div>`;
  const cop=s=>!s.k&&!s.sp?'':`<details class="cop"><summary>שדה אחר שדה ל-Copilot ול-Gemini</summary><div class="cop-in">`
    +cf('name','Name',`<span class="cf-name">${E(s.t)}</span>`)+cf('desc','Description',`<span class="cf-desc">${E(s.desc)}</span>`)
    +cf('ins','Instructions','ההוראות מהתיבה שלמעלה','בלי השורות ״שם״ ו״תיאור״')
    +(s.k?cf('k','Knowledge',`<ul class="cf-k">${s.k.map(u=>`<li dir="auto">${H(u)}</li>`).join('')}</ul>`,'אתרים ציבוריים. ב-Copilot מוסיפים כל כתובת בנפרד, עד 4. במקום המסומן כותבים את כתובת האתר של הרשות.'):'')
    +(s.sp?cf('sp','Starter prompts',`<ol class="cf-sp">${s.sp.map(x=>`<li>${H(x)}</li>`).join('')}</ol>`,'כל שורה בשדה משלה.'):'')
    +`<button type="button" class="copy all" data-f="all">העתקת כל הסקיל, עם כל השדות</button></div></details>`;

  /* which demo files fit a prompt: the ones that name it, else the ones of its topic */
  function filesOf(g,i){
    const named=files.filter(f=>f.use.includes(i.id)), more=(i.s?F.skill[i.id]:F.group[g.k])||[];
    const out=(named.length?named:more.map(k=>files.find(f=>f.id===k))).slice(0,3).map(f=>[`files/${f.f}`,f.name,f.t,f.src]);
    if(i.id==='report-hotline-week'){ const f=F.city[0]; out.push([f.href,f.name,`${f.dept}: ${f.topic}`]); }
    return out;
  }
  function inside(g,i){
    const dl=filesOf(g,i);
    return `<div class="box"><pre>${i.s?full(i.s):H(i.x)}</pre></div>
      <div class="btns">${i.s?'<button type="button" class="copy" data-m="make">העתקה ליצירת סקיל</button><button type="button" class="copy sec" data-m="chat">העתקה לשיחה רגילה</button>':'<button type="button" class="copy">העתקה</button>'}</div>
      ${i.s?cop(i.s):''}
      ${dl.length?`<p class="ff">קובץ לתרגול: ${dl.map(d=>`<a href="${d[0]}" download="${E(d[1])}">${E(d[2])}</a> (${d[3]?`מקור: <a href="${E(d[3][1])}" target="_blank" rel="noopener">${E(d[3][0])}</a>`:'פיקטיבי'})`).join(' · ')}</p>`:''}`;
  }
  const row=(g,i)=>`<details class="p" id="${i.id}"${g.open?' open':''}><summary><span>${E(i.t)}${i.who?` <small>${E(i.who)}</small>`:''}</span></summary><div class="pin">${inside(g,i)}</div></details>`;
  const group=g=>{ const n=g.items.length, w=g.k==='auto'||g.k==='call'?'סקילים':'פרומפטים'; return `<details class="g" id="${g.k}"${g.open?' open':''}><summary>${E(g.t)}<small>${n===1?'פרומפט אחד':`${n} ${w}`}</small></summary>${g.note?`<p class="note">${E(g.note)}</p>`:''}${g.items.map(i=>row(g,i)).join('')}</details>`; };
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
  /* one Copilot field, or all of them as one labelled text */
  const field=b=>{ const pin=b.closest('.pin'), q=x=>{ const e=pin.querySelector(x); return e?e.textContent.trim():''; }, li=x=>[...pin.querySelectorAll(x+' li')].map(l=>l.textContent.trim());
    const v={name:q('.cf-name'),desc:q('.cf-desc'),ins:q('pre .ins'),k:li('.cf-k').join('\n'),sp:li('.cf-sp').join('\n')};
    return v[b.dataset.f]!==undefined?v[b.dataset.f]:`Name:\n${v.name}\n\nDescription:\n${v.desc}\n\nInstructions:\n${v.ins}\n\nKnowledge:\n${v.k}\n\nStarter prompts:\n${v.sp}`; };
  document.addEventListener('click',async e=>{
    const b=e.target.closest('.copy'); if(!b) return;
    const t=b.dataset.f?field(b):(b.dataset.m==='make'?'צור לי Skill לפי ההגדרות האלה, בלי לשנות את הכללים:\n\n':b.dataset.m==='chat'?'עבוד בשיחה הזאת לפי הנוהל הבא. אשר במשפט אחד, וחכה לבקשה שלי.\n\n':'')+b.closest('.pin').querySelector('pre').textContent;
    const ok=await put(t); toast(ok?(b.dataset.f&&b.dataset.f!=='all'?'הועתק. עכשיו מדביקים בשדה המתאים':'הועתק. עכשיו מדביקים בצ׳אט'):'ההעתקה נחסמה. סמנו את הטקסט והעתיקו ידנית');
    if(!ok) return; const o=b.dataset.o||(b.dataset.o=b.textContent); b.textContent='הועתק ✓'; b.classList.add('ok');
    setTimeout(()=>{ b.textContent=o; b.classList.remove('ok'); },1600);
  });
  document.addEventListener('paste',e=>{ if(!e.target.closest||!e.target.closest('mark')) return; e.preventDefault(); document.execCommand('insertText',false,(e.clipboardData.getData('text/plain')||'').replace(/\r/g,'')); });
  document.addEventListener('keydown',e=>{ if(e.key==='Enter'&&e.target.closest&&e.target.closest('mark')){ e.preventDefault(); e.target.blur(); } });
})();
