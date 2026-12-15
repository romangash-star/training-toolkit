/* /advanced/: one view per part (Roman, 15.12: "not one long page that shows everything").
   The home shows the title, the authority chip, the open-data card and the grid of parts; every part (bank.js parts,
   #role, #skills, #bonus) is its own view, chosen by the hash, so the browser's Back button works and every old address
   still works: #canvas opens the part, #dashboard-1 or #meta-prompt-1 opens its part scrolled to that prompt, #role the
   worksheet. #all (the back button) is the home, at the grid. Runs last, after app.js and role.js have drawn the parts. */
(()=>{
  'use strict';
  const $=id=>document.getElementById(id), B=document.body, T0=document.title;
  const PART='#parts>section,#prompts>#skills,#prompts>#bonus';
  const main=document.querySelector('main>.w'); if(!main||!$('prompts')) return;

  const back=document.createElement('nav'); back.className='backbar'; back.setAttribute('aria-label','חזרה');
  back.innerHTML='<a href="#all">← כל הפרומפטים</a>';
  main.prepend(back);

  let first=true;
  function route(){
    const h=decodeURIComponent(location.hash.slice(1));
    const el=h&&h!=='all'?$(h):null, sec=el&&(el.matches(PART)?el:el.closest(PART));
    document.querySelectorAll(PART).forEach(s=>s.classList.toggle('on',s===sec));
    B.classList.toggle('adv-part',!!sec); B.classList.toggle('adv-home',!sec); B.classList.toggle('adv-role',!!sec&&sec.id==='role');
    if(!sec){
      document.title=T0;
      /* back from a part (or #all): to the grid; a plain first visit stays at the top */
      if(!first||h==='all'){ const r=document.querySelector('h2.rec'); r&&r.scrollIntoView(); }
      else if(el) el.scrollIntoView();
      first=false; return;
    }
    const h2=sec.querySelector('h2'); document.title=(h2?h2.firstChild.textContent.trim():'')+' · העמקה בבינה מלאכותית';
    for(let d=el;d&&d!==sec;d=d.parentElement) if(d.matches('details')) d.open=true;
    if(el.id==='role'){ const rs=$('role-sheet'); if(rs) rs.open=true; }
    /* after the other hash handlers (app.js, role.js) have run */
    requestAnimationFrame(()=>{ if(el===sec) window.scrollTo(0,0); else el.scrollIntoView(); });
    first=false;
  }
  window.addEventListener('hashchange',route); route();
})();
