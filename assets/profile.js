/* One profile for every authority and every AI tool.
   Stored in localStorage "romanai_profile": {kind:'city'|'council', local:bool, name:'', code:<authority code>|'', tool:'copilot-free'|'copilot-paid'|'gemini'}.
   The picker asks only for the authority's name (autocomplete from assets/authorities-lite.js) and the tool;
   kind and local (מועצה מקומית) come from the list. A choice from the list is also stored as "adv_auth",
   the key of the open-data page /advanced/files/, which writes this profile back. An old 'chatgpt' reads as copilot-free.
   Markup API (filled on load and on every change):
     data-p="auth|auth-the|unit|units|unit1|residents|name|tool"   text for the chosen authority / tool
     data-kind-only="city" | "council"             shown only for that kind
     data-tool-only="gemini copilot-paid ..."      shown only for those tools
     data-tool-open="העתקה ופתיחה ב-{tool}"        <a>: href = the tool's address; any element: label from the template
     data-rp-picker                                the full picker goes here (hubs)
     data-rp-picker="compact"                      one line ("מותאם ל... · שינוי"); the picker opens under it, and is open while no authority is chosen
   JS API: window.RP = {get(), set(o), term(key), tool(), open(), onChange(fn), apply(root)}
   On tool pages a one-line bar under the header shows the choice, with "שינוי" that opens the picker inline. */
(function(){
  'use strict';
  if(window.RP) return;
  var K='romanai_profile', AK='adv_auth';
  var BASE=(function(){ try{ return new URL('.',document.currentScript.src).href; }catch(e){ return ''; } })();
  var TOOLS={
    'copilot-free':{id:'copilot-free',name:'Copilot Chat',desc:'חינמי, עם החשבון הארגוני',url:'https://m365copilot.com'},
    'copilot-paid':{id:'copilot-paid',name:'Microsoft 365 Copilot',desc:'בתשלום, גם בתוך Word, Excel ו-PowerPoint',url:'https://m365copilot.com'},
    'gemini':{id:'gemini',name:'Gemini',desc:'חינמי, עם חשבון Google',url:'https://gemini.google.com/app'}
  };
  var TERMS={
    city:{auth:'עירייה','auth-the':'העירייה',unit:'שכונה',units:'שכונות',unit1:'שכונה אחת',residents:'תושבי העיר',kind:'עירייה'},
    council:{auth:'מועצה','auth-the':'המועצה',unit:'יישוב',units:'יישובים',unit1:'יישוב אחד',residents:'תושבי המועצה',kind:'מועצה אזורית'},
    local:{auth:'מועצה','auth-the':'המועצה',unit:'שכונה',units:'שכונות',unit1:'שכונה אחת',residents:'תושבי היישוב',kind:'מועצה מקומית'}
  };
  function tk(p){ return p.kind==='council'?'council':p.local?'local':'city'; }
  /* "עיריית יבנה", "המועצה המקומית כפר ורדים", "המועצה האזורית עמק יזרעאל" */
  function full(p){ var n=p.name.trim(); if(!n) return TERMS[tk(p)].kind; return ({city:'עיריית ',local:'המועצה המקומית ',council:'המועצה האזורית '})[tk(p)]+n; }
  var subs=[];
  function read(){ try{ return JSON.parse(localStorage.getItem(K)||'{}')||{}; }catch(e){ return {}; } }
  function get(){
    var p=read();
    return {kind:p.kind==='council'?'council':'city', local:p.kind!=='council'&&!!p.local, name:typeof p.name==='string'?p.name:'', code:p.code||'', tool:TOOLS[p.tool]?p.tool:'copilot-free'};
  }
  function set(o){
    var p=get(); for(var k in o) if(Object.prototype.hasOwnProperty.call(o,k)) p[k]=o[k];
    try{ localStorage.setItem(K,JSON.stringify(p)); }catch(e){}
    fire();
  }
  function idOrg(){ try{ return (JSON.parse(localStorage.getItem('toolkit_identity')||'{}').org||'').trim(); }catch(e){ return ''; } }
  function term(key){
    var p=get();
    if(key==='name') return p.name.trim()||idOrg()||'הרשות';
    if(key==='tool') return TOOLS[p.tool].name;
    if(key==='full') return full(p);
    return TERMS[tk(p)][key]||'';
  }
  function tool(){ return TOOLS[get().tool]; }
  function open(){ window.open(tool().url,'_blank','noopener'); }
  function onChange(fn){ if(typeof fn==='function') subs.push(fn); }
  function fire(){ apply(document); var p=get(); subs.forEach(function(f){ try{ f(p); }catch(e){} }); }
  window.addEventListener('storage',function(e){ if(e.key===K) fire(); });

  function apply(root){
    root=root||document; var p=get(), t=tool();
    root.querySelectorAll('[data-p]').forEach(function(el){ el.textContent=term(el.getAttribute('data-p')); });
    root.querySelectorAll('[data-kind-only]').forEach(function(el){ el.hidden=el.getAttribute('data-kind-only').split(/\s+/).indexOf(p.kind)<0; });
    root.querySelectorAll('a[data-auth-files]').forEach(function(el){ var h=el.getAttribute('href').split('#')[0]; el.setAttribute('href',p.code?h+'#'+p.code:h); });
    root.querySelectorAll('[data-tool-only]').forEach(function(el){ el.hidden=el.getAttribute('data-tool-only').split(/\s+/).indexOf(p.tool)<0; });
    root.querySelectorAll('[data-tool-open]').forEach(function(el){
      var tpl=el.getAttribute('data-tool-open');
      if(tpl) el.textContent=tpl.replace('{tool}',t.name);
      if(el.tagName==='A'){ el.href=t.url; el.target='_blank'; el.rel='noopener'; }
    });
    root.querySelectorAll('.rp-picker').forEach(sync);
    root.querySelectorAll('.rp-now').forEach(function(el){ el.innerHTML=summary(); });
  }
  function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function summary(){
    var p=get();
    var f=full(p).replace(/^ה(?=מועצה)/,'');
    return 'מותאם ל'+'<b>'+esc(f)+'</b> · כלי: <b>'+esc(TOOLS[p.tool].name)+'</b>';
  }

  /* ---------- the list of authorities (loaded once, only where a picker is used) ---------- */
  var lite=null, liteWait=[];
  function loadLite(cb){
    if(window.AUTH_LITE){ lite=window.AUTH_LITE; cb(lite); return; }
    liteWait.push(cb); if(liteWait.length>1) return;
    var s=document.createElement('script'); s.src=BASE+'authorities-lite.js?v=1';
    s.onload=function(){ lite=window.AUTH_LITE||[]; liteWait.splice(0).forEach(function(f){ f(lite); }); };
    s.onerror=function(){ lite=[]; liteWait.splice(0).forEach(function(f){ f(lite); }); };
    document.head.appendChild(s);
  }
  /* spelling people write in more than one way counts as the same; "עיריית" and "מועצה אזורית" in front are ignored */
  function Z(s){ return String(s||'').replace(/^\s*(עיריית|עירית|עירייה|המועצה המקומית|מועצה מקומית|המועצה האזורית|מועצה אזורית|מ\.א\.?|מ\.מ\.?|מועצת)\s+/,'').replace(/["'׳״.()]/g,'').replace(/[-־–]/g,' ').replace(/יי/g,'י').replace(/וו/g,'ו').replace(/\s+/g,' ').trim(); }
  function match(v){ var z=Z(v); if(!z||!lite) return null; for(var i=0;i<lite.length;i++) if(Z(lite[i][1])===z) return lite[i]; return null; }
  function fromRow(a){ return {name:a[1], code:a[0], kind:a[2]==='r'?'council':'city', local:a[2]==='l'}; }
  function setAuth(a){ set(fromRow(a)); try{ localStorage.setItem(AK,String(a[0])); }catch(e){} }
  var KL={c:'עירייה',l:'מועצה מקומית',r:'מועצה אזורית'};

  /* ---------- picker ---------- */
  var uid=0;
  function pickerHtml(withHead){
    var u='rp'+(++uid);
    var tools=Object.keys(TOOLS).map(function(k){ var t=TOOLS[k];
      return '<label class="rp-opt"><input type="radio" name="'+u+'-tool" value="'+k+'"><span><b>'+t.name+'</b><small>'+t.desc+'</small></span></label>'; }).join('');
    return (withHead?'<h2 class="rp-h" id="'+u+'-h">התאמה לרשות שלכם</h2><p class="rp-lead">כותבים את שם הרשות ובוחרים כלי. הדוגמאות, המילים והפרומפטים באתר יתאימו. נשמר רק בדפדפן הזה.</p>':'')+
      '<div class="rp-grid">'+
        '<div class="rp-set rp-auth">'+
          '<label class="rp-lbl" for="'+u+'-name">מאיזו רשות אתם?</label>'+
          '<div class="rp-combo"><input class="rp-name-in" id="'+u+'-name" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="'+u+'-list" autocomplete="off" spellcheck="false" placeholder="כתבו שם, למשל: יבנה">'+
          '<ul class="rp-list" id="'+u+'-list" role="listbox" aria-label="רשויות" hidden></ul></div>'+
          '<p class="rp-found" aria-live="polite"></p>'+
        '</div>'+
        '<fieldset class="rp-set"><legend>הכלי שעובדים איתו</legend><div class="rp-tools">'+tools+'</div></fieldset>'+
      '</div><p class="rp-status" role="status" aria-live="polite"></p>';
  }
  function found(box){
    var p=get(), el=box.querySelector('.rp-found'); if(!el) return;
    if(!p.name.trim()){ el.textContent=''; return; }
    el.textContent=p.code?full(p):'בחרו את הרשות מהרשימה';
    el.classList.toggle('miss',!p.code);
  }
  function sync(box){
    var p=get();
    box.querySelectorAll('input[type=radio]').forEach(function(r){ r.checked=p.tool===r.value; });
    var n=box.querySelector('.rp-name-in'); if(n && document.activeElement!==n) n.value=p.name;
    found(box);
  }
  function wire(box){
    var st=box.querySelector('.rp-status'), tm;
    function saved(){ st.textContent='נשמר'; clearTimeout(tm); tm=setTimeout(function(){ st.textContent=''; },1800); }
    box.addEventListener('change',function(e){
      var r=e.target; if(r.type!=='radio') return;
      set({tool:r.value}); saved();
    });
    var n=box.querySelector('.rp-name-in'), ul=box.querySelector('.rp-list'), nt, hits=[], at=-1;
    loadLite(function(){});
    function close(){ ul.hidden=true; n.setAttribute('aria-expanded','false'); n.removeAttribute('aria-activedescendant'); at=-1; }
    function mark(i){ at=i; ul.querySelectorAll('li').forEach(function(li,k){ li.setAttribute('aria-selected',String(k===i)); }); if(i>=0) n.setAttribute('aria-activedescendant',ul.id+'-'+i); }
    /* up to 8 names: those that start with what was typed first, then those that contain it */
    function suggest(){
      loadLite(function(L){
        var z=Z(n.value); if(!z){ close(); return; }
        var a=[],b=[]; L.forEach(function(r){ var x=Z(r[1]); if(x.indexOf(z)===0) a.push(r); else if(x.indexOf(z)>0) b.push(r); });
        a.sort(function(p,q){ return p[1].length-q[1].length; }); hits=a.concat(b).slice(0,8);
        if(!hits.length || (hits.length===1 && Z(hits[0][1])===z && get().code===hits[0][0])){ close(); return; }
        ul.innerHTML=hits.map(function(r,i){ return '<li role="option" id="'+ul.id+'-'+i+'" aria-selected="false" data-i="'+i+'"><b>'+esc(r[1])+'</b><small>'+KL[r[2]]+'</small></li>'; }).join('');
        ul.hidden=false; n.setAttribute('aria-expanded','true'); at=-1;
      });
    }
    function pick(r){ n.value=r[1]; setAuth(r); close(); saved(); }
    function take(){
      var v=n.value.trim();
      loadLite(function(){ var a=match(v); if(a) setAuth(a); else set({name:v, code:''}); saved(); });
    }
    n.addEventListener('input',function(){ suggest(); clearTimeout(nt); nt=setTimeout(take,350); });
    n.addEventListener('focus',function(){ if(n.value.trim()) suggest(); });
    n.addEventListener('keydown',function(e){
      if(e.key==='ArrowDown'&&!ul.hidden){ e.preventDefault(); mark(Math.min(at+1,hits.length-1)); }
      else if(e.key==='ArrowUp'&&!ul.hidden){ e.preventDefault(); mark(Math.max(at-1,0)); }
      else if(e.key==='Enter'){ e.preventDefault(); clearTimeout(nt); if(!ul.hidden&&hits.length) pick(hits[at>=0?at:0]); else take(); }
      else if(e.key==='Escape'&&!ul.hidden){ e.stopPropagation(); close(); }
    });
    ul.addEventListener('mousedown',function(e){ e.preventDefault(); });
    ul.addEventListener('click',function(e){ var li=e.target.closest('li'); if(li){ clearTimeout(nt); pick(hits[+li.dataset.i]); } });
    n.addEventListener('blur',function(){ setTimeout(close,100); });
    sync(box);
  }
  function makePicker(host,withHead){
    host.classList.add('rp-picker'); host.innerHTML=pickerHtml(withHead);
    if(withHead){ host.setAttribute('aria-labelledby',host.querySelector('.rp-h').id); }
    wire(host);
  }
  function compact(host){
    var id='rpC'+(++uid);
    host.classList.add('rp-compact');
    host.innerHTML='<div class="rp-cline"><span class="rp-now"></span><button type="button" class="rp-change" aria-expanded="false" aria-controls="'+id+'">שינוי</button></div><div class="rp-cpanel" id="'+id+'" hidden></div>';
    var btn=host.querySelector('.rp-change'), panel=host.querySelector('.rp-cpanel');
    function show(on){
      if(on && !panel.firstChild) makePicker(panel,false);
      panel.hidden=!on; btn.setAttribute('aria-expanded',String(on)); btn.textContent=on?'סגירה':'שינוי';
    }
    btn.addEventListener('click',function(){ show(panel.hidden); if(!panel.hidden){ var f=panel.querySelector('.rp-name-in'); if(f) f.focus(); } });
    host.addEventListener('keydown',function(e){ if(e.key==='Escape' && !panel.hidden){ show(false); btn.focus(); } });
    if(!get().name.trim()) show(true);
  }
  function bar(){
    var box=document.createElement('div'); box.className='rp-bar';
    var id='rpPanel'+(++uid);
    box.innerHTML='<div class="rp-line"><span class="rp-now"></span><button type="button" class="rp-change" aria-expanded="false" aria-controls="'+id+'">שינוי</button></div>'+
      '<div class="rp-panel" id="'+id+'" hidden></div>';
    var anchor=document.querySelector('header.bar:not(.plain)')||document.querySelector('.wayfind')||document.querySelector('.topbar');
    if(anchor) anchor.insertAdjacentElement('afterend',box); else document.body.insertBefore(box,document.body.firstChild);
    var btn=box.querySelector('.rp-change'), panel=box.querySelector('.rp-panel');
    btn.addEventListener('click',function(){
      var openNow=panel.hidden;
      if(openNow && !panel.firstChild) makePicker(panel,false);
      panel.hidden=!openNow; btn.setAttribute('aria-expanded',String(openNow)); btn.textContent=openNow?'סגירה':'שינוי';
      if(openNow){ var f=panel.querySelector('input:checked'); if(f) f.focus(); }
    });
    box.addEventListener('keydown',function(e){ if(e.key==='Escape' && !panel.hidden){ btn.click(); btn.focus(); } });
  }

  var CSS='.rp-picker{background:var(--surface-card,#fffdf8);border:1px solid var(--line,#e3d8c6);border-radius:4px;padding:16px 18px;margin:0 0 22px;font-family:var(--font-sans,Arial);direction:rtl;color:var(--ink,#2a211b)}'+
    '.rp-h{font-size:19px;line-height:1.3;margin:0 0 2px;color:var(--teal,#2f5da8)}.rp-lead{margin:0 0 12px;font-size:14.5px;color:var(--ink-muted,#6b5d52)}'+
    '.rp-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:14px}'+
    '.rp-set{border:0;margin:0;padding:0;min-width:0}.rp-set legend{font-weight:700;font-size:15px;margin-bottom:6px;padding:0}'+
    '.rp-tools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}'+
    '.rp-opt{display:flex;align-items:flex-start;gap:8px;padding:8px 10px;border:1.5px solid var(--line,#e3d8c6);border-radius:4px;background:#fff;cursor:pointer;margin-bottom:6px;font-size:15px;line-height:1.3}'+
    '.rp-tools .rp-opt{margin:0}.rp-opt input{margin:2px 0 0;accent-color:var(--teal,#2f5da8);width:17px;height:17px;flex:0 0 auto}'+
    '.rp-opt small{display:block;font-size:13px;color:var(--ink-muted,#6b5d52);font-weight:400}'+
    '.rp-opt:has(input:checked){border-color:var(--teal,#2f5da8);background:var(--teal-tint,#e4ebf7)}'+
    '.rp-opt:has(input:focus-visible){outline:2px solid var(--teal,#2f5da8);outline-offset:2px}'+
    '.rp-lbl{display:block;font-weight:700;font-size:15px;margin:0 0 6px}'+
    '.rp-name-in{width:100%;box-sizing:border-box;padding:10px 12px;border:1.5px solid var(--line,#e3d8c6);border-radius:4px;font:inherit;font-size:17px;background:#fff}'+
    '.rp-name-in:focus{outline:2px solid var(--teal,#2f5da8);outline-offset:1px;border-color:var(--teal,#2f5da8)}'+
    '.rp-combo{position:relative}'+
    '.rp-list{position:absolute;inset-inline:0;top:100%;z-index:60;margin:2px 0 0;padding:4px 0;list-style:none;background:#fff;border:1.5px solid var(--teal,#2f5da8);border-radius:4px;box-shadow:0 8px 20px rgba(20,30,50,.16);max-height:320px;overflow:auto}'+
    '.rp-list li{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:8px 12px;cursor:pointer;font-size:16px}'+
    '.rp-list li small{font-size:13px;color:var(--ink-muted,#6b5d52)}'+
    '.rp-list li:hover,.rp-list li[aria-selected="true"]{background:var(--teal-tint,#e4ebf7)}'+
    '.rp-found{margin:6px 0 0;font-size:14.5px;font-weight:700;color:var(--teal,#2f5da8);min-height:1.3em}.rp-found.miss{color:#9a4a12;font-weight:400}'+
    '.rp-status{margin:8px 0 0;min-height:1.2em;font-size:13.5px;color:var(--success,#2e7d4f);font-weight:700}'+
    '.rp-bar{background:var(--surface-200,#f2eadc);border-bottom:1px solid var(--line,#e3d8c6);font-family:var(--font-sans,Arial);direction:rtl;font-size:14.5px;color:var(--ink,#2a211b)}'+
    '.rp-line{max-width:1120px;margin:0 auto;padding:6px 24px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}'+
    '.rp-change{font:inherit;font-weight:700;color:var(--teal,#2f5da8);background:none;border:1px solid transparent;border-radius:4px;padding:2px 8px;cursor:pointer;text-decoration:underline;min-height:32px}'+
    '.rp-change:hover{background:var(--teal-tint,#e4ebf7)}'+
    '.rp-panel{max-width:1120px;margin:0 auto;padding:0 24px 12px}.rp-panel .rp-picker{margin:0}.rp-panel.rp-picker{background:none;border:0;padding:0 24px 12px}'+
    '.rp-compact{border:1.5px solid var(--line,#e3d8c6);border-radius:4px;background:var(--surface-card,#fffdf8);font-family:var(--font-sans,Arial);direction:rtl;margin:0 0 14px}'+
    '.rp-cline{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:6px 14px;font-size:15.5px}'+
    '.rp-cpanel{padding:4px 14px 12px;border-top:1px solid var(--line,#e3d8c6)}.rp-cpanel.rp-picker{background:none;border:0;border-top:1px solid var(--line,#e3d8c6);border-radius:0;margin:0;padding:12px 14px}'+
    '[data-tool-only][hidden],[data-kind-only][hidden]{display:none!important}'+
    '@media (max-width:700px){.rp-grid,.rp-tools{grid-template-columns:1fr}.rp-line{padding:6px 16px}.rp-panel.rp-picker{padding:0 16px 12px}}';

  function start(){
    if(!document.getElementById('rp-css')){ var s=document.createElement('style'); s.id='rp-css'; s.textContent=CSS; document.head.appendChild(s); }
    var hosts=document.querySelectorAll('[data-rp-picker]');
    hosts.forEach(function(h){ if(h.getAttribute('data-rp-picker')==='compact') compact(h); else makePicker(h,true); });
    adopt();
    var tag=document.querySelector('script[src*="site.js"]');
    var isTool=tag && tag.dataset.crumbs && !hosts.length && !document.body.hasAttribute('data-rp-off');
    if(isTool) bar();
    apply(document);
  }
  /* an authority chosen on the open-data page, before any choice here: take it */
  function adopt(){
    var p=get(), c=''; try{ c=localStorage.getItem(AK)||''; }catch(e){}
    if(p.name || !c) return;
    loadLite(function(L){ for(var i=0;i<L.length;i++) if(String(L[i][0])===c){ set(fromRow(L[i])); return; } });
  }
  window.RP={get:get,set:set,term:term,tool:tool,tools:TOOLS,open:open,onChange:onChange,apply:apply};
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',start); else start();
})();
