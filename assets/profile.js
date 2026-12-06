/* One profile for every authority and every AI tool.
   Stored in localStorage "romanai_profile": {kind:'city'|'council', name:'', tool:'copilot-free'|'copilot-paid'|'gemini'|'chatgpt'}.
   Markup API (filled on load and on every change):
     data-p="auth|auth-the|unit|units|unit1|residents|name|tool"   text for the chosen authority / tool
     data-kind-only="city" | "council"             shown only for that kind
     data-tool-only="gemini copilot-paid ..."      shown only for those tools
     data-tool-open="העתקה ופתיחה ב-{tool}"        <a>: href = the tool's address; any element: label from the template
     data-rp-picker                                the full picker goes here (hubs)
   JS API: window.RP = {get(), set(o), term(key), tool(), open(), onChange(fn), apply(root)}
   On tool pages a one-line bar under the header shows the choice, with "שינוי" that opens the picker inline. */
(function(){
  'use strict';
  if(window.RP) return;
  var K='romanai_profile';
  var TOOLS={
    'copilot-free':{id:'copilot-free',name:'Copilot Chat',desc:'חינמי, עם החשבון הארגוני',url:'https://m365copilot.com'},
    'copilot-paid':{id:'copilot-paid',name:'Microsoft 365 Copilot',desc:'בתשלום, גם בתוך Word, Excel ו-PowerPoint',url:'https://m365copilot.com'},
    'gemini':{id:'gemini',name:'Gemini',desc:'חינמי, עם חשבון Google',url:'https://gemini.google.com/app'},
    'chatgpt':{id:'chatgpt',name:'ChatGPT',desc:'חינמי',url:'https://chatgpt.com/'}
  };
  var TERMS={
    city:{auth:'עירייה','auth-the':'העירייה',unit:'שכונה',units:'שכונות',unit1:'שכונה אחת',residents:'תושבי העיר',kind:'עירייה'},
    council:{auth:'מועצה','auth-the':'המועצה',unit:'יישוב',units:'יישובים',unit1:'יישוב אחד',residents:'תושבי המועצה',kind:'מועצה אזורית'}
  };
  var subs=[];
  function read(){ try{ return JSON.parse(localStorage.getItem(K)||'{}')||{}; }catch(e){ return {}; } }
  function get(){
    var p=read();
    return {kind:p.kind==='council'?'council':'city', name:typeof p.name==='string'?p.name:'', tool:TOOLS[p.tool]?p.tool:'copilot-free'};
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
    return (TERMS[p.kind]||TERMS.city)[key]||'';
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
    var p=get(), n=p.name.trim();
    return 'מותאם ל<b>'+esc(TERMS[p.kind].kind+(n?' '+n:''))+'</b> · כלי: <b>'+esc(TOOLS[p.tool].name)+'</b>';
  }

  /* ---------- picker ---------- */
  var uid=0;
  function pickerHtml(withHead){
    var u='rp'+(++uid);
    var tools=Object.keys(TOOLS).map(function(k){ var t=TOOLS[k];
      return '<label class="rp-opt"><input type="radio" name="'+u+'-tool" value="'+k+'"><span><b>'+t.name+'</b><small>'+t.desc+'</small></span></label>'; }).join('');
    return (withHead?'<h2 class="rp-h" id="'+u+'-h">התאמה לרשות שלכם</h2><p class="rp-lead">הדוגמאות, המילים והכפתורים באתר יתאימו לבחירה. נשמר רק בדפדפן הזה.</p>':'')+
      '<div class="rp-grid">'+
        '<fieldset class="rp-set"><legend>סוג הרשות</legend>'+
          '<label class="rp-opt"><input type="radio" name="'+u+'-kind" value="city"><span><b>עירייה</b><small>שכונות</small></span></label>'+
          '<label class="rp-opt"><input type="radio" name="'+u+'-kind" value="council"><span><b>מועצה אזורית</b><small>יישובים</small></span></label>'+
          '<label class="rp-name" for="'+u+'-name">שם הרשות <small>(לא חובה)</small></label>'+
          '<input class="rp-name-in" id="'+u+'-name" type="text" autocomplete="off" placeholder="למשל: עמק יזרעאל">'+
        '</fieldset>'+
        '<fieldset class="rp-set"><legend>הכלי שעובדים איתו</legend><div class="rp-tools">'+tools+'</div></fieldset>'+
      '</div><p class="rp-status" role="status" aria-live="polite"></p>';
  }
  function sync(box){
    var p=get();
    box.querySelectorAll('input[type=radio]').forEach(function(r){ r.checked=(r.name.slice(-5)==='-kind'?p.kind:p.tool)===r.value; });
    var n=box.querySelector('.rp-name-in'); if(n && document.activeElement!==n) n.value=p.name;
  }
  function wire(box){
    var st=box.querySelector('.rp-status'), tm;
    function saved(){ st.textContent='נשמר ✓'; clearTimeout(tm); tm=setTimeout(function(){ st.textContent=''; },1800); }
    box.addEventListener('change',function(e){
      var r=e.target; if(r.type!=='radio') return;
      set(r.name.slice(-5)==='-kind'?{kind:r.value}:{tool:r.value}); saved();
    });
    var n=box.querySelector('.rp-name-in'), nt;
    n.addEventListener('input',function(){ clearTimeout(nt); nt=setTimeout(function(){ set({name:n.value.trim()}); saved(); },350); });
    sync(box);
  }
  function makePicker(host,withHead){
    host.classList.add('rp-picker'); host.innerHTML=pickerHtml(withHead);
    if(withHead){ host.setAttribute('aria-labelledby',host.querySelector('.rp-h').id); }
    wire(host);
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

  var CSS='.rp-picker{background:var(--surface-card,#fffdf8);border:1px solid var(--line,#e3d8c6);border-radius:8px;padding:16px 18px;margin:0 0 22px;font-family:var(--font-sans,Arial);direction:rtl;color:var(--ink,#2a211b)}'+
    '.rp-h{font-size:19px;line-height:1.3;margin:0 0 2px;color:var(--teal,#1f5f5b)}.rp-lead{margin:0 0 12px;font-size:14.5px;color:var(--ink-muted,#6b5d52)}'+
    '.rp-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:14px}'+
    '.rp-set{border:0;margin:0;padding:0;min-width:0}.rp-set legend{font-weight:700;font-size:15px;margin-bottom:6px;padding:0}'+
    '.rp-tools{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}'+
    '.rp-opt{display:flex;align-items:flex-start;gap:8px;padding:8px 10px;border:1.5px solid var(--line,#e3d8c6);border-radius:6px;background:#fff;cursor:pointer;margin-bottom:6px;font-size:15px;line-height:1.3}'+
    '.rp-tools .rp-opt{margin:0}.rp-opt input{margin:2px 0 0;accent-color:var(--teal,#1f5f5b);width:17px;height:17px;flex:0 0 auto}'+
    '.rp-opt small{display:block;font-size:13px;color:var(--ink-muted,#6b5d52);font-weight:400}'+
    '.rp-opt:has(input:checked){border-color:var(--teal,#1f5f5b);background:var(--teal-tint,#dcedea)}'+
    '.rp-opt:has(input:focus-visible){outline:2px solid var(--teal,#1f5f5b);outline-offset:2px}'+
    '.rp-name{display:block;font-weight:700;font-size:14.5px;margin:4px 0 4px}.rp-name small{font-weight:400;color:var(--ink-muted,#6b5d52)}'+
    '.rp-name-in{width:100%;box-sizing:border-box;padding:8px 10px;border:1.5px solid var(--line,#e3d8c6);border-radius:6px;font:inherit;font-size:15px;background:#fff}'+
    '.rp-status{margin:8px 0 0;min-height:1.2em;font-size:13.5px;color:var(--success,#2e7d4f);font-weight:700}'+
    '.rp-bar{background:var(--surface-200,#f2eadc);border-bottom:1px solid var(--line,#e3d8c6);font-family:var(--font-sans,Arial);direction:rtl;font-size:14.5px;color:var(--ink,#2a211b)}'+
    '.rp-line{max-width:1120px;margin:0 auto;padding:6px 24px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}'+
    '.rp-change{font:inherit;font-weight:700;color:var(--teal,#1f5f5b);background:none;border:1px solid transparent;border-radius:6px;padding:2px 8px;cursor:pointer;text-decoration:underline;min-height:32px}'+
    '.rp-change:hover{background:var(--teal-tint,#dcedea)}'+
    '.rp-panel{max-width:1120px;margin:0 auto;padding:0 24px 12px}.rp-panel .rp-picker{margin:0}.rp-panel.rp-picker{background:none;border:0;padding:0 24px 12px}'+
    '[data-tool-only][hidden],[data-kind-only][hidden]{display:none!important}'+
    '@media (max-width:700px){.rp-grid,.rp-tools{grid-template-columns:1fr}.rp-line{padding:6px 16px}.rp-panel.rp-picker{padding:0 16px 12px}}';

  function start(){
    if(!document.getElementById('rp-css')){ var s=document.createElement('style'); s.id='rp-css'; s.textContent=CSS; document.head.appendChild(s); }
    var hosts=document.querySelectorAll('[data-rp-picker]');
    hosts.forEach(function(h){ makePicker(h,true); });
    var tag=document.querySelector('script[src*="site.js"]');
    var isTool=tag && tag.dataset.crumbs && !hosts.length && !document.body.hasAttribute('data-rp-off');
    if(isTool) bar();
    apply(document);
  }
  window.RP={get:get,set:set,term:term,tool:tool,tools:TOOLS,open:open,onChange:onChange,apply:apply};
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',start); else start();
})();
