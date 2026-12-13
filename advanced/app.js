/* /advanced/: the list page (files, then prompts by topic) and /advanced/prompt/?p=<id>, one page per prompt. Content: bank.js, files.js. */
(()=>{
  'use strict';
  const A=window.ADV, F=window.ADV_FILES, $=id=>document.getElementById(id);
  const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const H=x=>E(x).replace(/\{\{([\s\S]*?)\}\}/g,(_,v)=>`<mark contenteditable="true" role="textbox" spellcheck="false" aria-label="להחלפה">${v}</mark>`);
  const N=n=>n.toLocaleString('he-IL');

  /* every prompt and skill, with its address and the topic it belongs to */
  const SKILL_TIP=['<b>ב-Gemini, חשבון פרטי (18+):</b> בתפריט הצד Customize, ואז Skills ו-Create. ממלאים שם, תיאור והוראות. בשיחה מקלידים / ובוחרים את הסקיל.',
    '<b>ב-Gemini, חשבון עבודה:</b> אם אין Skills, יוצרים Gem ומדביקים בו את אותן הוראות.',
    '<b>ב-Copilot:</b> עם רישיון Premium יש Skills. בלי רישיון, מדביקים את הסקיל בתחילת שיחה.'];
  const groups=[];
  const add=(part,k,t,note,items,tip)=>groups.push({part,k,t,note,tip,items});
  const plain=(k,items)=>items.map((i,n)=>({id:`${k}-${n+1}`,t:i[0],x:i[1]}));
  A.parts.forEach(p=>p.groups.forEach(g=>add(p.k,g.k,g.t,g.note,plain(g.k,g.items),p.tip)));
  const skills=w=>A.skills.filter(s=>s.when===w).map(s=>({id:s.id,t:s.t,who:s.who,s}));
  add('skills','new-skill','יצירת סקיל ראשון','',[{id:'skill-builder',t:A.builder.t,x:A.builder.x}],SKILL_TIP);
  add('skills','auto','סקילים שנדלקים לבד','Gemini קורא את התיאור, ומפעיל את הסקיל כשהוא מתאים לבקשה. אם הוא לא נדלק, מפעילים עם /.',skills('auto'),SKILL_TIP);
  add('skills','call','סקילים שמפעילים כשצריך','מקלידים / ואת השם, ומצרפים את החומר.',skills('call'),SKILL_TIP);
  add('skills','improve-skill','לשפר, להמיר ולבדוק סקיל','',plain('improve-skill',A.improve),SKILL_TIP);
  A.bonus.forEach(g=>add('bonus',g.k,g.t,'',plain(g.k,g.items)));
  const byId={}; groups.forEach(g=>g.items.forEach(i=>byId[i.id]={g,i}));
  const files=[...F.open,...F.fake];

  const one=document.body.classList.contains('adv-one'), root=one?'../':'';
  const link=id=>one?`?p=${id}`:`prompt/?p=${id}`;
  const list=(g,cur)=>`<ul class="pl">${g.items.map(i=>`<li><a href="${link(i.id)}" data-g="${g.k}"${i.id===cur?' aria-current="page"':''}><span>${E(i.t)}${i.who?` <small>${E(i.who)}</small>`:''}</span></a></li>`).join('')}</ul>`;

  function listPage(){
    const card=f=>`<article class="fcard"><h4>${E(f.t)}</h4><p class="m"><bdi>${f.kind}</bdi>${f.rows?` · ${N(f.rows)} שורות`:''}</p><p>${E(f.d)}</p>${f.src?`<p class="m">מקור: <a href="${f.src[1]}" target="_blank" rel="noopener">${E(f.src[0])}</a></p>`:''}<p class="try">לנסות: ${f.use.map(u=>`<a href="${link(u)}" data-g="files">${E(byId[u].i.t)}</a>`).join(' · ')}</p><div class="sp"></div><a class="dl" href="files/${f.f}" download="${E(f.name)}" aria-label="הורדה: ${E(f.t)}">הורדה</a></article>`;
    $('fopen').innerHTML=F.open.map(card).join('');
    $('ffake').innerHTML=F.fake.map(card).join('');
    $('fcity').innerHTML=`<details class="g" id="city-files"><summary>עוד 10 קובצי Excel לפי מחלקות<small>פיקטיבי</small></summary><ul class="cl">${F.city.map(f=>`<li><span><b>${E(f.dept)}</b>: ${E(f.topic)}</span><small>${N(f.rows)} שורות</small><a href="${f.href}" download="${E(f.name)}" aria-label="הורדה: ${E(f.dept)}, ${E(f.topic)}">הורדה</a></li>`).join('')}</ul><div class="zip"><a class="dl" href="${F.cityZip.href}" download="${E(F.cityZip.name)}">הורדת כל ה-10 (ZIP)</a></div></details>`;
    const group=g=>{ const n=g.items.length, w=g.k==='auto'||g.k==='call'?'סקילים':'פרומפטים'; return `<details class="g" id="${g.k}"><summary>${E(g.t)}<small>${n===1?'פרומפט אחד':`${n} ${w}`}</small></summary>${g.note?`<p class="note">${E(g.note)}</p>`:''}${list(g)}</details>`; };
    const of=k=>groups.filter(g=>g.part===k).map(group).join('');
    $('parts').innerHTML=A.parts.map(p=>`<section id="${p.k}"><h2><span class="n">${p.n}</span>${E(p.t)}</h2><p class="sl">${E(p.lead)}</p>${of(p.k)}${p.k==='data'?'<p class="more">רוצים עוד? <a href="../data/excel-prompts/">בנק של 132 פרומפטים לאקסל</a></p>':''}</section>`).join('');
    $('skillsl').innerHTML=of('skills'); $('bonusl').innerHTML=of('bonus');
    /* the browser's own "back" should also land on the topic the visitor left from */
    document.addEventListener('click',e=>{ const a=e.target.closest('a[data-g]'); if(a) history.replaceState(null,'','#'+a.dataset.g); });
    const go=()=>{ const k=decodeURIComponent(location.hash.slice(1)); if(!k) return;
      if(byId[k]&&!$(k)){ location.replace(link(k)); return; }
      const el=$(k); if(!el) return; if(el.matches('details')) el.open=true; el.scrollIntoView(); };
    window.addEventListener('hashchange',go); go();
  }

  const ARROW='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const full=s=>`שם: ${s.id}\nתיאור: ${s.desc}\n\nהוראות:\n${s.body}`;
  function onePage(){
    const id=new URLSearchParams(location.search).get('p'), hit=Object.prototype.hasOwnProperty.call(byId,id||'')&&byId[id];
    if(!hit){ location.replace('../#prompts'); return; }
    const {g,i}=hit, back=`<a class="backbtn" href="../#${g.k}">${ARROW}חזרה לכל הפרומפטים</a>`;
    document.title=`${i.t} · בינה מלאכותית למתקדמים`;
    const named=files.filter(f=>f.use.includes(id)), more=(i.s?F.skill[id]:F.group[g.k])||[];
    const ff=(named.length?named:more.map(k=>files.find(f=>f.id===k))).slice(0,3);
    const hot=id==='report-hotline-week'?[F.city[0]]:[];
    const dl=[...ff.map(f=>[`../files/${f.f}`,f.name,f.t]),...hot.map(f=>['../'+f.href,f.name,`${f.dept}: ${f.topic}`])];
    $('one').innerHTML=`<p class="where">${E(g.t)}</p><h1>${E(i.t)}</h1>
      ${i.s?`<p class="sl"><code>/${i.s.id}</code> · ${E(i.s.who)}</p>`:/\{\{/.test(i.x)?'<p class="sl">לוחצים על מה ש<mark>מסומן</mark>, מחליפים ומעתיקים.</p>':''}
      <div class="box"><pre id="txt">${i.s?E(full(i.s)):H(i.x)}</pre></div>
      <div class="btns">${i.s?'<button type="button" class="copy" data-m="make">העתקה ליצירת סקיל</button><button type="button" class="copy sec" data-m="chat">העתקה לשיחה רגילה</button>':'<button type="button" class="copy">העתקה</button>'}</div>
      ${dl.length?`<h2 class="s">קובץ שמתאים לזה</h2><div class="ff">${dl.map(d=>`<a class="dl" href="${d[0]}" download="${E(d[1])}">${E(d[2])}</a>`).join('')}</div>`:''}
      ${g.tip?`<div class="tip"><h2>איפה מדביקים?</h2>${g.tip.map(t=>`<p>${t}</p>`).join('')}</div>`:''}
      ${g.items.length>1?`<h2 class="s">עוד ב״${E(g.t)}״</h2><div class="sib">${list(g,id)}</div>`:'<p></p>'}
      ${back}`;
    /* the bar's button, always on screen, goes back to the topic this prompt came from */
    document.addEventListener('DOMContentLoaded',()=>{ const b=document.querySelector('.wayfind .back'); if(b) b.href=`../#${g.k}`; });
    let tm; const toast=t=>{ const e=$('toast'); e.textContent=t; e.classList.add('on'); clearTimeout(tm); tm=setTimeout(()=>e.classList.remove('on'),1800); };
    const put=async t=>{ try{ await navigator.clipboard.writeText(t); return true; }catch(_){ const a=document.createElement('textarea'); a.value=t; a.style.cssText='position:fixed;opacity:0'; document.body.append(a); a.select(); let ok=false; try{ ok=document.execCommand('copy'); }catch(_){} a.remove(); return ok; } };
    document.addEventListener('click',async e=>{
      const b=e.target.closest('.copy'); if(!b) return;
      const t=(b.dataset.m==='make'?'צור לי Skill לפי ההגדרות האלה, בלי לשנות את הכללים:\n\n':b.dataset.m==='chat'?'עבוד בשיחה הזאת לפי הנוהל הבא. אשר במשפט אחד, וחכה לבקשה שלי.\n\n':'')+$('txt').textContent;
      const ok=await put(t); toast(ok?'הועתק. עכשיו מדביקים בצ׳אט':'ההעתקה נחסמה. סמנו את הטקסט והעתיקו ידנית');
      if(!ok) return; const o=b.dataset.o||(b.dataset.o=b.textContent); b.textContent='הועתק ✓'; b.classList.add('ok');
      setTimeout(()=>{ b.textContent=o; b.classList.remove('ok'); },1600);
    });
    document.addEventListener('paste',e=>{ if(!e.target.closest||!e.target.closest('mark')) return; e.preventDefault(); document.execCommand('insertText',false,(e.clipboardData.getData('text/plain')||'').replace(/\r/g,'')); });
    document.addEventListener('keydown',e=>{ if(e.key==='Enter'&&e.target.closest&&e.target.closest('mark')){ e.preventDefault(); e.target.blur(); } });
  }
  if(one) onePage(); else listPage();
})();
