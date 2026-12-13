/* /advanced/: prompts by topic. Every prompt opens in place, under its title. Content: bank.js; the demo files a prompt suggests: files.js. */
(()=>{
  'use strict';
  const A=window.ADV, F=window.ADV_FILES, $=id=>document.getElementById(id);
  const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const H=x=>E(x).replace(/\{\{([\s\S]*?)\}\}/g,(_,v)=>`<mark contenteditable="true" role="textbox" spellcheck="false" aria-label="להחלפה">${v}</mark>`);

  /* every prompt and skill, with its address and the topic it belongs to */
  const SKILL_TIP=['<b>ב-Gemini, חשבון פרטי (18+):</b> בתפריט הצד Customize, ואז Skills ו-Create. ממלאים שם, תיאור והוראות. בשיחה מקלידים / ובוחרים את הסקיל.',
    '<b>ב-Gemini, חשבון עבודה:</b> אם אין Skills, יוצרים Gem ומדביקים בו את אותן הוראות.',
    '<b>ב-Copilot:</b> עם רישיון Premium יש Skills. בלי רישיון, מדביקים את הסקיל בתחילת שיחה.'];
  const groups=[];
  const add=(part,k,t,note,items)=>groups.push({part,k,t,note,items});
  const plain=(k,items)=>items.map((i,n)=>({id:`${k}-${n+1}`,t:i[0],x:i[1]}));
  A.parts.forEach(p=>p.groups.forEach(g=>add(p.k,g.k,g.t,g.note,plain(g.k,g.items))));
  const skills=w=>A.skills.filter(s=>s.when===w).map(s=>({id:s.id,t:s.t,who:s.who,s}));
  add('skills','new-skill','יצירת סקיל ראשון','',[{id:'skill-builder',t:A.builder.t,x:A.builder.x}]);
  add('skills','auto','סקילים שנדלקים לבד','Gemini קורא את התיאור, ומפעיל את הסקיל כשהוא מתאים לבקשה. אם הוא לא נדלק, מפעילים עם /.',skills('auto'));
  add('skills','call','סקילים שמפעילים כשצריך','מקלידים / ואת השם, ומצרפים את החומר.',skills('call'));
  add('skills','improve-skill','לשפר, להמיר ולבדוק סקיל','',plain('improve-skill',A.improve));
  A.bonus.forEach(g=>add('bonus',g.k,g.t,'',plain(g.k,g.items)));
  const files=[...F.open,...F.fake];

  const full=s=>`שם: ${s.id}\nתיאור: ${s.desc}\n\nהוראות:\n${s.body}`;

  /* which demo files fit a prompt: the ones that name it, else the ones of its topic */
  function filesOf(g,i){
    const named=files.filter(f=>f.use.includes(i.id)), more=(i.s?F.skill[i.id]:F.group[g.k])||[];
    const out=(named.length?named:more.map(k=>files.find(f=>f.id===k))).slice(0,3).map(f=>[`files/${f.f}`,f.name,f.t,f.src]);
    if(i.id==='report-hotline-week'){ const f=F.city[0]; out.push([f.href,f.name,`${f.dept}: ${f.topic}`]); }
    return out;
  }
  function inside(g,i){
    const dl=filesOf(g,i);
    return `<div class="box"><pre>${i.s?E(full(i.s)):H(i.x)}</pre></div>
      <div class="btns">${i.s?'<button type="button" class="copy" data-m="make">העתקה ליצירת סקיל</button><button type="button" class="copy sec" data-m="chat">העתקה לשיחה רגילה</button>':'<button type="button" class="copy">העתקה</button>'}</div>
      ${dl.length?`<p class="ff">קובץ לתרגול: ${dl.map(d=>`<a href="${d[0]}" download="${E(d[1])}">${E(d[2])}</a> (${d[3]?`מקור: <a href="${E(d[3][1])}" target="_blank" rel="noopener">${E(d[3][0])}</a>`:'פיקטיבי'})`).join(' · ')}</p>`:''}`;
  }
  const row=(g,i)=>`<details class="p" id="${i.id}"><summary><span>${E(i.t)}${i.who?` <small>${E(i.who)}</small>`:''}</span></summary><div class="pin">${inside(g,i)}</div></details>`;
  const group=g=>{ const n=g.items.length, w=g.k==='auto'||g.k==='call'?'סקילים':'פרומפטים'; return `<details class="g" id="${g.k}"><summary>${E(g.t)}<small>${n===1?'פרומפט אחד':`${n} ${w}`}</small></summary>${g.note?`<p class="note">${E(g.note)}</p>`:''}${g.items.map(i=>row(g,i)).join('')}</details>`; };
  const of=k=>groups.filter(g=>g.part===k).map(group).join('');
  const tip=t=>`<details class="tip"><summary>איפה מדביקים?</summary>${t.map(x=>`<p>${x}</p>`).join('')}</details>`;

  $('parts').innerHTML=A.parts.map(p=>`<section id="${p.k}"><h2><span class="n">${p.n}</span>${E(p.t)}</h2><p class="sl">${E(p.lead)}</p>${tip(p.tip)}${of(p.k)}${p.k==='data'?'<p class="more">רוצים עוד? <a href="../data/excel-prompts/">בנק של 132 פרומפטים לאקסל</a></p>':''}</section>`).join('');
  $('skillsl').innerHTML=tip(SKILL_TIP)+of('skills'); $('bonusl').innerHTML=of('bonus');

  /* #dashboard opens a topic, #deck-1 or #toshav-clear opens one prompt inside its topic */
  const go=()=>{ const el=$(decodeURIComponent(location.hash.slice(1))); if(!el) return;
    for(let d=el;d;d=d.parentElement) if(d.matches('details')) d.open=true; el.scrollIntoView(); };
  window.addEventListener('hashchange',go); go();

  let tm; const toast=t=>{ const e=$('toast'); e.textContent=t; e.classList.add('on'); clearTimeout(tm); tm=setTimeout(()=>e.classList.remove('on'),1800); };
  const put=async t=>{ try{ await navigator.clipboard.writeText(t); return true; }catch(_){ const a=document.createElement('textarea'); a.value=t; a.style.cssText='position:fixed;opacity:0'; document.body.append(a); a.select(); let ok=false; try{ ok=document.execCommand('copy'); }catch(_){} a.remove(); return ok; } };
  document.addEventListener('click',async e=>{
    const b=e.target.closest('.copy'); if(!b) return;
    const t=(b.dataset.m==='make'?'צור לי Skill לפי ההגדרות האלה, בלי לשנות את הכללים:\n\n':b.dataset.m==='chat'?'עבוד בשיחה הזאת לפי הנוהל הבא. אשר במשפט אחד, וחכה לבקשה שלי.\n\n':'')+b.closest('.pin').querySelector('pre').textContent;
    const ok=await put(t); toast(ok?'הועתק. עכשיו מדביקים בצ׳אט':'ההעתקה נחסמה. סמנו את הטקסט והעתיקו ידנית');
    if(!ok) return; const o=b.dataset.o||(b.dataset.o=b.textContent); b.textContent='הועתק ✓'; b.classList.add('ok');
    setTimeout(()=>{ b.textContent=o; b.classList.remove('ok'); },1600);
  });
  document.addEventListener('paste',e=>{ if(!e.target.closest||!e.target.closest('mark')) return; e.preventDefault(); document.execCommand('insertText',false,(e.clipboardData.getData('text/plain')||'').replace(/\r/g,'')); });
  document.addEventListener('keydown',e=>{ if(e.key==='Enter'&&e.target.closest&&e.target.closest('mark')){ e.preventDefault(); e.target.blur(); } });
})();
