/* "היום בהכשרה": the button on /go/ and the page /today/.
   One entry per training day. An entry shows only on its own date (Israel time) and disappears by itself at midnight.
   To prepare a training: add an entry below. Nothing else has to change. Preview before the day: /go/?day=2026-12-31
     date   yyyy-mm-dd
     place  "עיריית יבנה"      short: the name after "הכשרת"
     code, name, kind          the authority as in assets/authorities-lite.js (kind: c city, l local council, r regional council)
     logo   file in assets/places/, or ''
     title  the name of the training and the meeting
     links  [address from the site's root, title, one short line]   in the order of the day */
(function(){
  'use strict';
  var DAYS=[
    {date:'2026-12-31', place:'עיריית יבנה', short:'יבנה', code:2660, name:'יבנה', kind:'c', logo:'yavne.png',
     title:'קבלת החלטות מבוססת נתונים · יום\u00a03',
     links:[
      ['advanced/#skills','סוכנים ב-Copilot','הוראות מוכנות להעתקה, עם השם של עיריית יבנה.'],
      ['data/day3/','פתרון ומצגות','הכלים של יום 3: מפתחים פתרון, בונים מצגת ומעלים אותה.']
     ]}
  ];
  var ROOT=new URL('..',document.currentScript.src).href;
  function now(){
    var q=new URLSearchParams(location.search).get('day'); if(/^\d{4}-\d\d-\d\d$/.test(q||'')) return q;
    try{ return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Jerusalem',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()); }
    catch(e){ return new Date().toISOString().slice(0,10); }
  }
  var d=now(), list=DAYS.filter(function(x){ return x.date===d; });
  function E(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function logo(t){ return t.logo?'<img src="'+ROOT+'assets/places/'+E(t.logo)+'" alt="">':''; }
  var qs=new URLSearchParams(location.search).get('day')?'?day='+d:'';

  /* the button on /go/ */
  var spot=document.querySelector('[data-today]');
  if(spot&&list.length){
    spot.innerHTML=list.map(function(t){ return '<a class="todaybtn" href="'+ROOT+'today/'+qs+'#'+t.code+'">'+logo(t)+
      '<span><b>היום בהכשרת '+E(t.short)+'? לחצו כאן</b><small>'+E(t.title)+'</small></span><i aria-hidden="true">←</i></a>'; }).join('');
    spot.hidden=false;
  }

  /* the page /today/: sets the authority for the whole site, then shows the day's links */
  var page=document.querySelector('[data-today-page]');
  if(page){
    var t=list.filter(function(x){ return String(x.code)===location.hash.slice(1); })[0]||(list.length===1?list[0]:null);
    if(!t){ location.replace(ROOT+'go/'+qs); return; }
    try{
      var p={}; try{ p=JSON.parse(localStorage.getItem('romanai_profile')||'{}')||{}; }catch(e){}
      p.kind=t.kind==='r'?'council':'city'; p.local=t.kind==='l'; p.name=t.name; p.code=t.code;
      localStorage.setItem('romanai_profile',JSON.stringify(p)); localStorage.setItem('adv_auth',String(t.code));
    }catch(e){}
    document.getElementById('t-logo').innerHTML=logo(t);
    document.getElementById('t-h').textContent='היום בהכשרה: '+t.place;
    document.getElementById('t-p').textContent=t.title;
    page.innerHTML=t.links.map(function(l,i){ return '<a class="cardlink tcard" href="'+ROOT+E(l[0])+'"><span class="tn">'+(i+1)+'</span><h2>'+E(l[1])+'</h2><p>'+E(l[2])+'</p></a>'; }).join('');
  }
})();
