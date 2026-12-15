/* /advanced/#role: the exercise "מה אני עושה ברשות?" (in the deck right after the security slide, before writing prompts).
   The same questions and the same behaviour as stage 00 of /data-ai/ (data-ai/dataai.js, home()): each person for themselves,
   nothing is kept or sent anywhere, the page warns before it is closed, and everything can be exported at any moment as a
   picture (drawn on a canvas, no library) or a Word file. Added here: "where can AI help me". Drawn after the first part
   (#meta, the prompt that builds prompts) by this file, which runs after app.js; #role opens it. */
(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const after=$('meta')||null, parts=$('parts'); if(!parts) return;
  const Q=[['me_name','שם','לא חובה','input'],
           ['me_role','1. מה התפקיד שלי ברשות?','תפקיד, מחלקה ורשות','input'],
           ['me_big','2. משימות גדולות ומשמעותיות','פרויקטים, דוחות תקופתיים, החלטות. שורה לכל משימה.','area'],
           ['me_small','3. משימות יומיומיות וחזרתיות','מה חוזר כל יום או כל שבוע. שורה לכל משימה.','area'],
           ['me_data','4. באילו נתונים אני משתמש?','קבצים, מערכות, דוחות וטבלאות. שורה לכל אחד.','area'],
           ['me_ai','5. איפה AI יכול לעזור לי?','לכל משימה מהרשימות: מה הייתי מבקש מ-AI לעשות בה. שורה לכל רעיון.','area']];
  const sec=document.createElement('section'); sec.id='role';
  sec.innerHTML=`<h2>מה אני עושה ברשות?<small class="sub">דף עבודה אישי, לפני שכותבים פרומפטים</small></h2>
    <p class="sl">כל אחד לעצמו: התפקיד, המשימות, והמקומות שבהם AI יכול לעזור. מזה בוחרים על מה עובדים היום.</p>
    <details class="g rolesheet" id="role-sheet"><summary>דף העבודה<small>5 שאלות</small></summary>
      <div class="rs">
        <p class="rs-priv"><b>המידע לא נשמר ולא נשלח לשום מקום.</b> רוצים לשמור? מייצאים לתמונה או ל-Word.</p>
        ${Q.map(q=>`<div class="mq${q[3]==='input'?' short':''}"><label for="${q[0]}">${q[1]} <small>${q[2]}</small></label>${q[3]==='input'?`<input type="text" id="${q[0]}" autocomplete="off">`:`<textarea id="${q[0]}" rows="4"></textarea>`}</div>`).join('')}
        <div class="exbar"><span>ייצוא:</span><button type="button" id="exImg">תמונה</button><button type="button" id="exDoc">קובץ Word</button><span class="exmsg" id="exMsg" role="status"></span></div>
      </div>
    </details>`;
  if(after&&after.parentNode===parts) after.after(sec); else parts.prepend(sec);

  const val=id=>($(id).value||'').trim();
  const lines=id=>val(id).split(/\n+/).map(x=>x.replace(/^[\s•*\-–]+/,'').trim()).filter(Boolean);
  const data=()=>({name:val('me_name'),role:val('me_role'),parts:[['משימות גדולות ומשמעותיות',lines('me_big')],['משימות יומיומיות וחזרתיות',lines('me_small')],['הנתונים שאני משתמש בהם',lines('me_data')],['איפה AI יכול לעזור לי',lines('me_ai')]]});
  const empty=d=>!d.name&&!d.role&&d.parts.every(p=>!p[1].length);
  const today=()=>{ try{ return new Date().toLocaleDateString('he-IL'); }catch(_){ return ''; } };
  const fname=(d,ext)=>'מה אני עושה ברשות'+(d.name?' - '+d.name.replace(/[\\\/:*?"<>|]/g,''):'')+'.'+ext;
  const save=(blob,name)=>{ const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name; document.body.appendChild(a); a.click(); setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); },1500); };
  const msg=t=>{ const m=$('exMsg'); m.textContent=t; setTimeout(()=>{ if(m.textContent===t) m.textContent=''; },3000); };
  let dirty=false;
  sec.querySelectorAll('input,textarea').forEach(x=>x.addEventListener('input',()=>{ dirty=true; }));
  window.addEventListener('beforeunload',e=>{ if(dirty&&!empty(data())){ e.preventDefault(); e.returnValue=''; } });

  $('exDoc').onclick=()=>{
    const d=data(); if(empty(d)){ msg('עוד לא כתבתם כלום.'); return; }
    const body='<h1>מה אני עושה ברשות?</h1>'+(d.name?'<p><b>'+E(d.name)+'</b></p>':'')+(d.role?'<p>'+E(d.role)+'</p>':'')+
      d.parts.map(p=>'<h2>'+p[0]+'</h2>'+(p[1].length?'<ul>'+p[1].map(x=>'<li>'+E(x)+'</li>').join('')+'</ul>':'<p>-</p>')).join('')+
      '<p style="color:#777;font-size:10pt">העמקה בבינה מלאכותית · '+today()+'</p>';
    const doc='<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40"><head><meta charset="utf-8"><title>התפקיד שלי</title>'+
      '<style>body{font-family:Alef,Arial,sans-serif;direction:rtl;text-align:right;font-size:12pt}h1{font-size:18pt;color:#1e3f78}h2{font-size:14pt;margin-top:14pt}</style></head><body dir="rtl" lang="he">'+body+'</body></html>';
    save(new Blob(['﻿',doc],{type:'application/msword'}),fname(d,'doc')); dirty=false; msg('הקובץ ירד');
  };

  $('exImg').onclick=()=>{
    const d=data(); if(empty(d)){ msg('עוד לא כתבתם כלום.'); return; }
    const W=1200, P=70, F='Alef, Arial, sans-serif';
    function draw(ctx,measureOnly){
      let y=P; ctx.direction='rtl'; ctx.textAlign='right'; ctx.textBaseline='top';
      function wrap(t,size,weight,color,gap,indent){
        ctx.font=weight+' '+size+'px '+F; ctx.fillStyle=color;
        const words=t.split(/\s+/), max=W-2*P-(indent||0), out=[]; let line='';
        words.forEach(w=>{ const tst=line?line+' '+w:w; if(ctx.measureText(tst).width>max&&line){ out.push(line); line=w; } else line=tst; });
        if(line) out.push(line);
        out.forEach(l=>{ if(!measureOnly) ctx.fillText(l,W-P-(indent||0),y); y+=size*1.35; });
        y+=gap||0;
      }
      if(!measureOnly){ ctx.fillStyle='#1e3f78'; ctx.fillRect(0,0,W,14); }
      y+=10;
      wrap('מה אני עושה ברשות?',44,'700','#2a211b',14);
      if(d.name) wrap(d.name,30,'700','#2f5da8',2);
      if(d.role) wrap(d.role,28,'400','#5c4f45',10);
      d.parts.forEach(p=>{
        y+=18; wrap(p[0],32,'700','#b4502f',8);
        (p[1].length?p[1]:['-']).forEach(x=>{
          if(!measureOnly){ ctx.fillStyle='#b4502f'; ctx.beginPath(); ctx.arc(W-P-8,y+16,5,0,7); ctx.fill(); }
          wrap(x,27,'400','#2a211b',6,30); });
      });
      y+=30; wrap('העמקה בבינה מלאכותית · '+today(),22,'400','#8a7d72',0);
      return y+P;
    }
    const go=()=>{
      let c=document.createElement('canvas'), ctx=c.getContext('2d'); c.width=W; c.height=10;
      const H=Math.ceil(draw(ctx,true)); c.width=W; c.height=H; ctx=c.getContext('2d');
      ctx.fillStyle='#faf5ec'; ctx.fillRect(0,0,W,H); draw(ctx,false);
      c.toBlob(b=>{ if(b){ save(b,fname(d,'png')); dirty=false; msg('התמונה ירדה'); } else msg('הייצוא לא הצליח. נסו את Word.'); },'image/png');
    };
    if(document.fonts&&document.fonts.load) document.fonts.load('700 30px Alef').then(go,go); else go();
  };

  /* #role (the link on the slide) and #role-sheet open the sheet and scroll to it; app.js ran before this section existed */
  const open=()=>{ const h=decodeURIComponent(location.hash.slice(1)); if(h!=='role'&&h!=='role-sheet') return;
    $('role-sheet').open=true; sec.scrollIntoView(); };
  window.addEventListener('hashchange',open); open();
})();
