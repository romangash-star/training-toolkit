/* Small illustrated town motifs for the /advanced/ pages, in the style of the towns banner (tools/town_scenes.py).
   Use: <div data-scene="strip"></div> (also "banner" for a dark header band, "corner" for a card corner) and
   <script src="scene.js"></script> after it (from advanced/files/: ../scene.js). Options on the element:
   data-seed="3" picks another arrangement; data-train="1" adds the little train (strip only). Light: inline SVG, no images.
   AdvScene.render(root) draws elements added later. Motion only by CSS transform, and none with prefers-reduced-motion. */
(()=>{
  'use strict';
  if(window.AdvScene) return;
  const css=`.scn{display:block;position:relative;overflow:hidden;pointer-events:none;line-height:0}
.scn svg{display:block;width:100%;height:100%}
.scn-strip{height:64px;margin:36px 0 0}
.scn-strip.scn-train{height:84px}
.scn-banner{height:84px}
.scn-corner{width:132px;height:96px}
.scn .tr{animation:scn-tr 34s linear infinite}
.scn .bs{animation:scn-bs 48s linear infinite}
.scn .cl{animation:scn-cl 60s ease-in-out infinite alternate}
@keyframes scn-tr{from{transform:translateX(1700px)}to{transform:translateX(-320px)}}
@keyframes scn-bs{from{transform:translateX(-140px)}to{transform:translateX(1700px)}}
@keyframes scn-cl{to{transform:translateX(80px)}}
@media(prefers-reduced-motion:reduce){.scn .tr,.scn .bs,.scn .cl{animation:none}.scn .tr{transform:translateX(820px)}.scn .bs{transform:translateX(300px)}}`;
  const st=document.createElement('style'); st.id='scn-css'; st.textContent=css; document.head.appendChild(st);

  /* tiny seeded random, so the same element always looks the same */
  const rnd=seed=>{ let s=(seed*9301+49297)%233280||7; return ()=>(s=(s*9301+49297)%233280)/233280; };
  const r=(x,y,w,h,f,e='')=>`<rect x="${+x.toFixed(1)}" y="${+y.toFixed(1)}" width="${+w.toFixed(1)}" height="${+h.toFixed(1)}" fill="${f}"${e}/>`;
  const p=(d,f,e='')=>`<path d="${d}" fill="${f}"${e}/>`;
  const c=(x,y,rr,f)=>`<circle cx="${x}" cy="${y}" r="${rr}" fill="${f}"/>`;
  const ln=(d,s,w,e='')=>`<path d="${d}" fill="none" stroke="${s}" stroke-width="${w}"${e}/>`;

  /* motifs; x: left edge, g: ground line */
  function bldg(R,x,g,w,h,f,wf,lit){
    let a='',b=''; const cols=Math.max(2,Math.round(w/9)), rows=Math.max(1,Math.floor((h-8)/9)), cw=(w-6)/cols;
    for(let i=0;i<cols;i++) for(let j=0;j<rows;j++){ const d=`M${(x+3+cw*i+cw*.25).toFixed(1)} ${(g-h+5+j*9).toFixed(1)}h${(cw*.5).toFixed(1)}v4.5h-${(cw*.5).toFixed(1)}z`; if(R()<.13) b+=d; else a+=d; }
    return r(x,g-h,w,h,f)+(a?p(a,wf):'')+(b?p(b,lit||'#F5C56B'):'');
  }
  const tree=(x,g,s=1)=>r(x-1.5*s,g-12*s,3*s,12*s,'#7A5A3C')+c(x,g-19*s,10*s,'#4F8A55')+c(x-3.5*s,g-22*s,4.5*s,'#6BA56C');
  const cypress=(x,g,h=34)=>p(`M${x} ${g-h}q${h*.17} ${h*.5} ${h*.1} ${h}h-${h*.2}q-${h*.07} -${h*.5} ${h*.1} -${h}z`,'#2F6B4A');
  const palm=(x,g,h=40)=>ln(`M${x} ${g}q3 -${h/2} 0 -${h}`,'#8A6A45',3.5)+[[-17,6],[17,6],[-13,-6],[13,-6],[0,-12]].map(([dx,dy])=>ln(`M${x} ${g-h}q${dx/2} ${dy-7} ${dx} ${dy}`,'#3F8A57',3.5,' stroke-linecap="round"')).join('');
  const lamp=(x,g)=>r(x-1,g-34,2.2,34,'#33404F')+ln(`M${x} ${g-33}q0 -4 7 -4`,'#33404F',2)+r(x+5,g-38,7,4,'#33404F')+r(x+6,g-34,5,2.5,'#F0B95A');
  const bench=(x,g)=>r(x,g-9,26,3,'#B4502F')+r(x,g-15,26,3,'#B4502F')+r(x+2,g-15,2,15,'#33404F')+r(x+22,g-15,2,15,'#33404F');
  const bins=(x,g)=>['#E8872B','#2F5DA8','#3E8B63'].map((f,i)=>r(x+i*11,g-12,9,12,f)+r(x+i*11-1,g-14,11,3,'#33404F')).join('');
  const stop=(x,g)=>r(x,g-30,2,30,'#33404F')+r(x-2,g-34,40,4,'#1E3F78')+r(x+34,g-30,2,30,'#33404F')+r(x+3,g-26,28,16,'#DCE6F2',' opacity=".8"')+r(x+40,g-28,10,10,'#3E8B63')+r(x+44,g-18,2,18,'#33404F');
  function hall(x,g,s=1){ /* city hall: steps, columns, pediment, clock and a flag */
    const w=78*s, h=34*s, y=g-h; let o=r(x,y,w,h,'#FBF3E4')+r(x-3*s,g-4*s,w+6*s,4*s,'#DCC7A0');
    for(let i=0;i<5;i++) o+=r(x+7*s+i*15*s,y+6*s,5*s,h-10*s,'#E6D6B8');
    o+=p(`M${x-5*s} ${y}L${x+w/2} ${y-16*s}L${x+w+5*s} ${y}z`,'#B4502F')+c(x+w/2,y-6*s,4*s,'#FFFDF5')+ln(`M${x+w/2} ${y-6*s}v-2.5M${x+w/2} ${y-6*s}h2`,'#1E3F78',1)
      +r(x+w/2-1,y-34*s,1.6,18*s,'#6B7A90')+r(x+w/2+.6,y-34*s,18*s,12*s,'#fff')+r(x+w/2+.6,y-32.5*s,18*s,1.6*s,'#2F5DA8')+r(x+w/2+.6,y-25*s,18*s,1.6*s,'#2F5DA8')
      +p(`M${x+w/2-6*s} ${g-4*s}v-12q${6*s} -${8*s} ${12*s} 0v12z`,'#7A5A3C');
    return o;
  }
  const bus=(x,g)=>`<g transform="translate(${x} ${g-26})"><rect width="76" height="22" rx="3" fill="#3E8B63"/><path d="M5 4h10v8H5zM18 4h10v8H18zM31 4h10v8H31zM44 4h10v8H44z" fill="#CFE3F0"/><path d="M58 3h15v15H58z" fill="#CFE3F0"/><path d="M0 15h56v2.5H0z" fill="#F2B24C"/>${c(16,23,5,'#222B36')}${c(60,23,5,'#222B36')}</g>`;
  function train(g){ /* the train of the big scene, a bit smaller: nose to the left */
    const car=(X,w,nose)=>(nose?p(`M${X+w} 2V26H${X+3}Q${X-3} 26 ${X-2} 17L${X+8} 5Q${X+11} 2 ${X+18} 2z`,'#F7F9FC',' stroke="#9AA9BE" stroke-width="1"')+p(`M${X+3} 14L${X+10} 6H${X+21}V14z`,'#1E3F78')
        :r(X,2,w,24,'#F7F9FC',' rx="3" stroke="#9AA9BE" stroke-width="1"'))
      +r(X+(nose?5:2),18,w-(nose?7:4),4,'#2F5DA8')+r(X+(nose?8:2),15.5,w-(nose?10:4),1.6,'#C4552F')
      +p(Array.from({length:Math.floor((w-(nose?28:6))/12)},(_,i)=>`M${X+(nose?26:5)+i*12} 5h8v${nose?8:4}h-8z`+(nose?'':`M${X+5+i*12} 11h8v3h-8z`)).join(''),'#CFE3F0')
      +[X+10,X+20,X+w-20,X+w-10].map(v=>c(v,28,3.4,'#33404F')).join('');
    return `<g transform="translate(0 ${g-31})"><g class="tr">${car(0,82,1)}${r(82,11,4,7,'#6B7A90')}${car(86,78)}${r(164,11,4,7,'#6B7A90')}${car(168,78)}</g></g>`;
  }
  const cloud=(x,y,k)=>`<path transform="translate(${x} ${y}) scale(${k})" d="M0 22q-14 0 -14 -11t15 -10q6 -14 22 -11q14 2 16 13q14 -1 14 9t-13 10z" fill="#fff"/>`;

  const W=1600;
  /* a light street: low buildings far back, then trees, lamps, benches and a bus stop, sometimes a city hall */
  function strip(seed,withTrain){
    const R=rnd(seed), H=withTrain?84:64, g=withTrain?52:56; let back='',front='';
    const tones=['#DCE6F2','#E9EEF6','#F3E3C8','#EFE3CF'], wins=['#B9C9E0','#C9D6E6','#D9C29A','#D2BE98'];
    for(let x=-10;x<W;){ const w=24+R()*30, h=16+R()*30, t=Math.floor(R()*4); back+=bldg(R,x,g,w,h,tones[t],wins[t]); x+=w+4+R()*22; }
    const kinds=[tree,lamp,tree,bench,cypress,palm,bins,tree,lamp,stop];
    const hallAt=180+Math.floor(R()*5)*240;
    for(let x=30;x<W;){
      if(Math.abs(x-hallAt)<60){ front+=hall(hallAt-39,g,1)+tree(hallAt-56,g,.9)+tree(hallAt+56,g,.9); x=hallAt+90; continue; }
      const k=kinds[Math.floor(R()*kinds.length)]; front+=k===tree?tree(x,g,.8+R()*.4):k(x,g); x+=k===stop?80:k===bins?60:40+R()*60;
    }
    let ground=r(0,g,W,3,'#9CC98A')+r(0,g+3,W,H-g-3,'#E3D8C6')+r(0,g+3,W,1.2,'#D2C5AE');
    if(withTrain) ground=r(0,g,W,3,'#9CC98A')+r(0,g+3,W,22,'#9CC98A')+r(0,g+24,W,8,'#C8BBA6')+p(Array.from({length:Math.ceil(W/18)},(_,i)=>`M${i*18+3} ${g+27}h8v4h-8z`).join(''),'#8A6A45')+r(0,g+25,W,2.6,'#6B7A90');
    const extra=withTrain?train(g+28):R()<.5?`<g class="bs">${bus(0,g+1)}</g>`:'';
    return {vb:`0 0 ${W} ${H}`,body:back+ground+front+extra};
  }
  /* for a dark (navy) header: a quiet skyline in blues with a few lit windows, a city hall and the sea of roofs */
  function banner(seed){
    const R=rnd(seed), H=84, g=84; let o='', o2='';
    for(let x=-10;x<W;){ const w=22+R()*34, h=20+R()*44; o+=bldg(R,x,g,w,h,'#2A4F8E','#3A63A6','#F0B95A'); x+=w+2+R()*10; }
    const halls=[260+Math.floor(R()*3)*60,1080+Math.floor(R()*3)*60];
    for(let x=0;x<W;){ const w=30+R()*40, h=12+R()*26, k=R();
      if(halls.length&&x>=halls[0]){ halls.shift(); o2+=tree(x+8,g,.8)+hall(x+22,g,.9)+tree(x+100,g,.8); x+=116; continue; }
      if(k<.16){ o2+=cypress(x+8,g,26+R()*12)+tree(x+24,g,.85); x+=44; continue; }
      o2+=bldg(R,x,g,w,h,'#35609F','#4A74BD','#F0B95A'); x+=w+3+R()*16; }
    const sky=`<g class="cl" opacity=".18">${cloud(260,14,.8)}${cloud(980,6,.7)}</g>`;
    return {vb:`0 0 ${W} ${H}`,body:sky+o+o2};
  }
  /* a card corner: city hall with a tree, a lamp and a bench */
  function corner(){ const g=92; return {vb:'0 0 132 96',body:r(0,g,132,4,'#9CC98A')+tree(12,g,.9)+hall(26,g,.9)+lamp(108,g)+bench(96,g)}; }

  function render(root){
    (root||document).querySelectorAll('[data-scene]:not(.scn)').forEach((el,i)=>{
      const kind=el.dataset.scene, seed=+el.dataset.seed||i+1, t=el.dataset.train==='1';
      const s=kind==='banner'?banner(seed):kind==='corner'?corner():strip(seed,t);
      el.classList.add('scn','scn-'+(kind==='banner'||kind==='corner'?kind:'strip')); if(t) el.classList.add('scn-train');
      el.setAttribute('aria-hidden','true');
      el.innerHTML=`<svg viewBox="${s.vb}" preserveAspectRatio="${kind==='corner'?'xMidYMax meet':'xMidYMax slice'}" focusable="false">${s.body}</svg>`;
    });
  }
  window.AdvScene={render};
  render();
})();
