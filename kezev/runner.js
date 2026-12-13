/* the running Roman: his photo on a drawn body. pace -100..100. The Windows app draws the same figure (Runner.cs). */
window.Runner=function(canvas,headSrc){
  var x=canvas.getContext('2d'), img=new Image(), ph=0, t0=0, cur=0, target=0; img.src=headSrc;
  function limb(a,b,c,w,col){ x.strokeStyle=col; x.lineWidth=w; x.lineCap='round'; x.lineJoin='round'; x.beginPath(); x.moveTo(a[0],a[1]); x.lineTo(b[0],b[1]); if(c) x.lineTo(c[0],c[1]); x.stroke(); }
  function off(p,a,l){ return [p[0]+Math.sin(a)*l,p[1]+Math.cos(a)*l]; }   // a: from straight down, + is forward (right)
  function draw(now){
    var dt=Math.min(.05,(now-t0)/1000||0); t0=now; cur+=(target-cur)*Math.min(1,dt*3);
    var s=(cur+100)/200; ph+=dt*Math.PI*2*(.55+2.2*s*s);
    var d=Math.min(2,window.devicePixelRatio||1), W=canvas.clientWidth, H=canvas.clientHeight;
    if(canvas.width!==Math.round(W*d)){ canvas.width=Math.round(W*d); canvas.height=Math.round(H*d); }
    x.setTransform(d,0,0,d,0,0); x.clearRect(0,0,W,H);
    var m=34, bar=H-34, px=m+20+(W-2*m-40)*s, g=x.createLinearGradient(m,0,W-m,0);
    g.addColorStop(0,'#2f5da8'); g.addColorStop(.5,'#e3d8c6'); g.addColorStop(1,'#b4502f');
    x.fillStyle=g; x.beginPath(); x.rect(m,bar,W-2*m,8); x.fill(); x.fillStyle='#1e2a3f'; x.fillRect(W/2-1.5,bar-3,3,14);
    var k=(H-50)/200; x.save(); x.translate(px,bar); x.scale(k,k); figure(s); x.restore();
    requestAnimationFrame(draw);
  }
  function figure(s){
    var amp=.38+.5*s, bend=.55+1.1*s, lean=.04+.24*s, bob=-Math.abs(Math.sin(ph))*(3+7*s), hip=[0,-80+bob], neck=[hip[0]+Math.sin(lean)*52,hip[1]-Math.cos(lean)*52];
    x.fillStyle='rgba(30,42,63,.16)'; x.beginPath(); x.ellipse(0,0,30-bob*-.6,5,0,0,7); x.fill();
    if(s>.62){ x.strokeStyle='rgba(180,80,47,'+((s-.62)*1.8)+')'; x.lineWidth=4; x.lineCap='round'; for(var i=0;i<3;i++){ var q=(ph*9+i*23)%34; x.beginPath(); x.moveTo(-48-q,-120+i*36); x.lineTo(-74-q-s*18,-120+i*36); x.stroke(); } }
    function leg(p,a,b){ var th=.16*s+amp*Math.sin(p), kn=.12+bend*Math.max(0,Math.cos(p)), K=off(hip,th,38), F=off(K,th-kn,38), f=th-kn+1.35; limb(hip,K,F,17,a); limb(F,off(F,f,13),null,12,b); }
    function arm(p,a,b){ var u=-amp*1.15*Math.sin(p)+lean*-.5, S=[neck[0]-2,neck[1]+9], E=off(S,u,27), h=off(E,u+1.1+.5*s,25); limb(E,h,null,9,b); limb(S,E,null,13,a); }
    arm(ph+Math.PI,'#244a86','#c98f6d'); leg(ph+Math.PI,'#141c2b','#8f3d22');
    limb(hip,[hip[0],hip[1]+1],null,25,'#1e2a3f'); limb([hip[0]+Math.sin(lean)*8,hip[1]-8],neck,null,31,'#2f5da8');
    leg(ph,'#1e2a3f','#b4502f'); 
    x.save(); x.translate(neck[0]+4,neck[1]+6); x.rotate(lean*.5+Math.sin(ph*2)*.03); if(img.complete&&img.naturalWidth) x.drawImage(img,-34,-80,68,83); x.restore();
    arm(ph,'#3d6cb9','#dba583');
  }
  requestAnimationFrame(draw);
  return {set:function(v){target=v}};
};
