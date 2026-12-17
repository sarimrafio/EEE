/* Lecture 2 widgets: R/L/C, series RLC, power, PF correction, parallel RLC */
(function(){
'use strict';
const PI=Math.PI, rad=PI/180, deg=180/PI;
const T=(g,x,y,s,cls,anchor)=>g.appendChild(W.sv('text',{x:x,y:y,class:cls||'s m','text-anchor':anchor||'start',text:s}));
const arc=(g,cx,cy,r,a0,a1,cls)=>{ // angles in degrees, math orientation (ccw positive, y up)
  const p=a=>[cx+r*Math.cos(a*rad),cy-r*Math.sin(a*rad)];
  const s=p(a0),e=p(a1);
  g.appendChild(W.sv('path',{d:`M${s[0]} ${s[1]} A${r} ${r} 0 ${Math.abs(a1-a0)>180?1:0} ${a1>a0?0:1} ${e[0]} ${e[1]}`,class:cls||'sy thin'}));
};
const fmt=(x,d)=>W.trim(x,d||3);
const eng=(x,u)=>{const a=Math.abs(x);if(a>=1e6)return fmt(x/1e6,3)+' M'+u;if(a>=1e3)return fmt(x/1e3,3)+' k'+u;return fmt(x,3)+' '+u;};

/* ================= R, L, C one at a time ================= */
Widgets['l2-rlc']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const top=new W.Plot(left,{w:600,h:190,xmin:0,xmax:2,ymin:-1.3,ymax:1.3,xticks:[0,.5,1,1.5,2],xfmt:v=>v+'T',yticks:[-1,0,1],yfmt:()=>'',ml:20,mt:8,mb:24});
  top.svg.style.marginBottom='.6rem';
  const bot=new W.Plot(left,{w:600,h:170,xmin:0,xmax:2,ymin:-1.15,ymax:1.15,xticks:[0,.5,1,1.5,2],xfmt:v=>v+'T',yticks:[-1,0,1],yfmt:()=>'',ml:20,mt:8,mb:34,xlabel:'time (in periods of the supply)'});
  W.legend(left,[{color:'var(--v)',text:'voltage v'},{color:'var(--i)',text:'current i (drawn to its own scale)'},{color:'var(--p)',text:'power p = v·i (positive = into the element)'}]);
  const sel=W.seg(ctrl,[{k:'R',t:'Resistor'},{k:'L',t:'Inductor'},{k:'C',t:'Capacitor'}],'L',upd);
  const f=W.slider(ctrl,{label:'Frequency f',min:10,max:200,step:1,value:50,fmt:v=>v.toFixed(0)+' Hz',onInput:upd});
  const sR=W.slider(ctrl,{label:'Resistance R',min:5,max:100,step:1,value:20,fmt:v=>v.toFixed(0)+' Ω',onInput:upd});
  const sL=W.slider(ctrl,{label:'Inductance L',min:10,max:500,step:5,value:100,fmt:v=>v.toFixed(0)+' mH',onInput:upd});
  const sC=W.slider(ctrl,{label:'Capacitance C',min:10,max:500,step:5,value:100,fmt:v=>v.toFixed(0)+' µF',onInput:upd});
  const ro=W.readouts(right,[{k:'Z',label:'impedance Z',cls:'cv'},{k:'Im',label:'peak current (Vm = 10 V)',cls:'ci'},{k:'ph',label:'phase of i vs v'},{k:'P',label:'average power',cls:'cp'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function upd(){
    const k=sel.get(),fr=f.get(),w=2*PI*fr;
    sR.el.style.display=k==='R'?'':'none';sL.el.style.display=k==='L'?'':'none';sC.el.style.display=k==='C'?'':'none';
    f.el.style.opacity=k==='R'?.4:1;
    const Vm=10;let X,Im,ph,Zs,P,tip;
    if(k==='R'){X=sR.get();Im=Vm/X;ph=0;Zs=fmt(X,3)+' Ω';P=Vm*Im/2;tip='Ohm\'s law at every instant: <b>i = v / R</b>. The current is an exact copy of the voltage, so p = v·i is never negative.';}
    else if(k==='L'){X=w*sL.get()/1000;Im=Vm/X;ph=-90;Zs='j'+fmt(X,3)+' Ω';P=0;tip='<b>v = L·di/dt</b>: the voltage is the <i>slope</i> of the current. The current is at its peak when its slope is zero, which is when the voltage crosses zero, so <b>i lags v by 90°</b>. Raise f and X<sub>L</sub> = ωL grows, so the current shrinks.';}
    else{X=1/(w*sC.get()*1e-6);Im=Vm/X;ph=90;Zs='−j'+fmt(X,3)+' Ω';P=0;tip='<b>i = C·dv/dt</b>: the current is the <i>slope</i> of the voltage. It is largest when the voltage crosses zero, so <b>i leads v by 90°</b>. Raise f and X<sub>C</sub> = 1/ωC falls, so the current grows.';}
    top.clear();bot.clear();
    const N=400,pv=[],pi_=[],pp=[];
    for(let n=0;n<=N;n++){const x=2*n/N,a=2*PI*x;const v=Math.sin(a),i=Math.sin(a+ph*rad);pv.push([x,v]);pi_.push([x,.78*i]);pp.push([x,v*i]);}
    top.path(pv,'sv');top.path(pi_,'si');
    bot.area(pp.map(q=>[q[0],Math.max(q[1],0)]),0,'fillp');
    bot.area(pp.map(q=>[q[0],Math.min(q[1],0)]),0,'fillg');
    bot.path(pp,'sp');
    bot.hline(k==='R'?.5:0,'sy dash');
    bot.text(.03,1.0,k==='R'?'dashed line = average = ½ V_m I_m':'average = 0 (energy goes in, then comes back)','s ty');
    ro.set('Z',Zs);ro.set('Im',fmt(Im,3)+' A');
    ro.set('ph',ph===0?'i in phase with v':(ph<0?'i lags v by 90°':'i leads v by 90°'));
    ro.set('P',fmt(P,3)+' W');
    msg.innerHTML=tip;
  }
  upd();
};

/* ---------- shared drawing helpers for the series / parallel panels ---------- */
const CL={g:{s:'sg',f:'fg',t:'tg'},r:{s:'sr',f:'fr',t:'tr'},p:{s:'spu',f:'fpu',t:'tpu'},v:{s:'sv',f:'fv',t:'tv'},i:{s:'si',f:'fi',t:'ti'},y:{s:'sy',f:'fy',t:'ty'}};
/* Phasor panel: horizontal phasor H, then a vertical phasor v1 from its tip, then a second vertical phasor v2
   drawn sideways-offset from the end of v1, plus the total. All in the same scale. Returns nothing. */
function phasorPanel(svg,cfg){
  const {H,v1,v2,title,ref,nm,cs,lines}=cfg;
  const net=v1+v2,ymax=Math.max(0,v1,net),ymin=Math.min(0,v1,net);
  const top=50,bot=268,off=14;
  const k=Math.min(215/Math.max(H,1e-9),(bot-top)/Math.max(ymax-ymin,1e-9));
  const ox=44,oy=top+ymax*k,P=(x,y)=>[ox+x*k,oy-y*k];
  T(svg,14,20,title,'s b','start');
  // reference axis
  const tip=ox+H*k+6;
  W.arrowPx(svg,ox-10,oy,tip,oy,'ax','fm',8);
  // horizontal phasor
  let a=P(0,0),b=P(H,0);W.arrowPx(svg,a[0],a[1],b[0],b[1],CL[cs.H].s,CL[cs.H].f,10);
  // first vertical phasor, at x = H
  a=P(H,0);b=P(H,v1);if(Math.abs(v1)*k>2)W.arrowPx(svg,a[0],a[1],b[0],b[1],CL[cs[1]].s,CL[cs[1]].f,10);
  // second vertical phasor: shifted right by `off` px, with dashed connectors
  const d1=P(H,v1),d2=[d1[0]+off,d1[1]],e1=P(H,net),e2=[e1[0]+off,e1[1]];
  const dash=(p,q)=>svg.appendChild(W.sv('line',{x1:p[0],y1:p[1],x2:q[0],y2:q[1],class:'sm dash'}));
  if(Math.abs(v2)*k>2){dash(d1,d2);dash(e1,e2);W.arrowPx(svg,d2[0],d2[1],e2[0],e2[1],CL[cs[2]].s,CL[cs[2]].f,10);}
  // total
  a=P(0,0);b=P(H,net);
  const tr=Math.hypot(b[0]-a[0],b[1]-a[1]);
  if(tr>6)W.arrowPx(svg,a[0],a[1],b[0],b[1],CL[cs.T].s,CL[cs.T].f,11);
  const ph=Math.atan2(net,H)*deg;
  if(Math.abs(ph)>6&&tr>40)arc(svg,a[0],a[1],30,0,ph,'sy');
  // short names next to the arrows
  const nmL=(x,y,s,c,an)=>T(svg,x,y,s,'s b '+CL[c].t,an);
  const m1=P(H/2,0);nmL(m1[0],m1[1]+(net>=0?17:-8),nm.H,cs.H,'middle');
  if(Math.abs(v1)*k>14){const m=P(H,v1/2);let y=m[1]+4;if(Math.abs(m[1]-oy)<12)y=oy+(v1>0?-8:17);nmL(m[0]-7,y,nm[1],cs[1],'end');}
  if(Math.abs(v2)*k>14){const m=P(H,v1+v2/2);nmL(m[0]+off+7,m[1]+4,nm[2],cs[2],'start');}
  if(tr>34){const m=P(H/2,net/2);nmL(m[0]-6,m[1]+(net>=0?-8:17),nm.T,cs.T,'end');}
  // value legend on the right
  let ly=top+4;
  lines.forEach(l=>{T(svg,336,ly,l.s,'s b '+CL[l.c].t,'start');ly+=20;});
}
/* Triangle panel (impedance or admittance): horizontal A, vertical Bv, hypotenuse. */
function triPanel(svg,y0,cfg){
  const {A,Bv,title,nm,cs,foot}=cfg;
  const kz=Math.min(255/Math.max(A,1e-9),64/Math.max(Math.abs(Bv),1e-9));
  const ox=44,oy=y0+(Bv>=0?98:48);
  T(svg,14,y0+14,title,'s b','start');
  W.arrowPx(svg,ox,oy,ox+A*kz,oy,CL[cs.A].s,CL[cs.A].f,10);
  if(Math.abs(Bv)*kz>2)W.arrowPx(svg,ox+A*kz,oy,ox+A*kz,oy-Bv*kz,CL[cs.B].s,CL[cs.B].f,10);
  W.arrowPx(svg,ox,oy,ox+A*kz,oy-Bv*kz,CL[cs.H].s,CL[cs.H].f,11);
  T(svg,ox+A*kz/2,oy+(Bv>=0?17:-8),nm.A,'s b '+CL[cs.A].t,'middle');
  if(Math.abs(Bv)*kz>10)T(svg,ox+A*kz+8,oy-Bv*kz/2+4,nm.B,'s b '+CL[cs.B].t,'start');
  else T(svg,ox+A*kz+8,oy+4,nm.B,'s b '+CL[cs.B].t,'start');
  T(svg,ox+A*kz/2-6,oy-Bv*kz/2+(Bv>=0?-8:17),nm.H,'s b '+CL[cs.H].t,'end');
  const ph=Math.atan2(Bv,A)*deg;
  if(Math.abs(Bv)*kz>12)arc(svg,ox,oy,26,0,ph,'sy');
  if(foot)T(svg,14,y0+150,foot,'s m','start');
}

/* ================= series RLC ================= */
Widgets['l2-series']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,500,460);
  const R=W.slider(ctrl,{label:'Resistance R',min:1,max:100,step:1,value:30,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const L=W.slider(ctrl,{label:'Inductance L',min:1,max:300,step:1,value:100,fmt:v=>v.toFixed(0)+' mH',onInput:draw});
  const C=W.slider(ctrl,{label:'Capacitance C',min:5,max:300,step:1,value:50,fmt:v=>v.toFixed(0)+' µF',onInput:draw});
  const F=W.slider(ctrl,{label:'Frequency f',min:10,max:300,step:1,value:50,fmt:v=>v.toFixed(0)+' Hz',onInput:draw});
  const ro=W.readouts(right,[{k:'XL',label:'X_L = ωL'},{k:'XC',label:'X_C = 1/ωC'},{k:'Z',label:'impedance Z',cls:'cv'},{k:'I',label:'current I (RMS)',cls:'ci'},{k:'VR',label:'V_R',cls:'cg'},{k:'VL',label:'V_L',cls:'cr'},{k:'VC',label:'V_C',cls:'cpu'},{k:'pf',label:'power factor'},{k:'P',label:'real power P',cls:'cp'},{k:'f0',label:'X_L = X_C at f₀'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const r=R.get(),l=L.get()/1000,c=C.get()*1e-6,fr=F.get(),w=2*PI*fr;
    const XL=w*l,XC=1/(w*c),X=XL-XC,Zm=Math.hypot(r,X),ph=Math.atan2(X,r)*deg;
    const I=100/Zm,VR=I*r,VL=I*XL,VC=I*XC,f0=1/(2*PI*Math.sqrt(l*c));
    svg.innerHTML='';
    phasorPanel(svg,{H:VR,v1:VL,v2:-VC,title:'Phasor diagram  (current is the reference)',ref:{t:'I',c:'i'},
      nm:{H:'V_R',1:'V_L',2:'V_C',T:'V'},cs:{H:'g',1:'r',2:'p',T:'v'},
      lines:[{s:'V_R = '+fmt(VR,3)+' V',c:'g'},{s:'V_L = '+fmt(VL,3)+' V',c:'r'},{s:'V_C = '+fmt(VC,3)+' V',c:'p'},{s:'V = 100 V',c:'v'},{s:'φ = '+fmt(ph,3)+'°',c:'y'}]});
    triPanel(svg,300,{A:r,Bv:X,title:'Impedance triangle  (ohms)',nm:{A:'R = '+fmt(r,3),B:'X = '+fmt(X,3),H:'|Z| = '+fmt(Zm,3)},
      cs:{A:'g',B:X>=0?'r':'p',H:'v'},foot:'X = X_L − X_C = '+fmt(XL,3)+' − '+fmt(XC,3)+' = '+fmt(X,3)+' Ω'});
    ro.set('XL',fmt(XL,3)+' Ω');ro.set('XC',fmt(XC,3)+' Ω');ro.set('Z',fmt(Zm,3)+' ∠ '+fmt(ph,3)+'°');
    ro.set('I',fmt(I,3)+' A');ro.set('VR',fmt(VR,3)+' V');ro.set('VL',fmt(VL,3)+' V');ro.set('VC',fmt(VC,3)+' V');
    ro.set('pf',fmt(Math.cos(ph*rad),3)+(Math.abs(X)<1e-6*Zm?'':(X>0?' lagging':' leading')));
    ro.set('P',fmt(I*I*r,3)+' W');ro.set('f0',fmt(f0,3)+' Hz');
    let s;
    if(Math.abs(X)<0.02*Zm)s='<b>Resonance</b> (X<sub>L</sub> ≈ X<sub>C</sub>): the reactances cancel, Z = R, the current is largest and in phase with the voltage. This is Lecture 6.';
    else if(X>0)s='<b>Inductive</b> (X<sub>L</sub> > X<sub>C</sub>): the current <b>lags</b> the voltage by '+fmt(ph,3)+'°.';
    else s='<b>Capacitive</b> (X<sub>C</sub> > X<sub>L</sub>): the current <b>leads</b> the voltage by '+fmt(-ph,3)+'°.';
    const big=Math.max(VL,VC);
    if(big>100)s+=' Note V<sub>'+(VL>=VC?'L':'C')+'</sub> = '+fmt(big,3)+' V is <b>bigger than the 100 V supply</b>: it is cancelled by the other reactive voltage.';
    msg.innerHTML=s;
  }
  draw();
};

/* ================= power explorer ================= */
Widgets['l2-power']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:250,xmin:0,xmax:720,ymin:-1.25,ymax:2.75,xticks:[0,90,180,270,360,450,540,630,720],yticks:[-1,0,1,2],yfmt:v=>v+'',xlabel:'ωt (degrees)   ·   p is plotted in units of V·I',ml:36,mt:10,mb:34});
  plot.svg.style.marginBottom='.6rem';
  const svg=W.canvas(left,560,220);
  W.legend(left,[{color:'var(--p)',text:'instantaneous power p(t)'},{color:'var(--faint)',text:'v and i (faint)'}]);
  const V=W.slider(ctrl,{label:'Voltage V (RMS)',min:50,max:400,step:10,value:230,fmt:v=>v.toFixed(0)+' V',onInput:upd});
  const I=W.slider(ctrl,{label:'Current I (RMS)',min:1,max:30,step:1,value:10,fmt:v=>v.toFixed(0)+' A',onInput:upd});
  const ph=W.slider(ctrl,{label:'Phase angle φ',min:-90,max:90,step:1,value:37,fmt:v=>(v>0?'+':'')+v.toFixed(0)+'°',onInput:upd});
  const row=W.el('div',{style:'display:flex;gap:.4rem;flex-wrap:wrap'});ctrl.appendChild(row);
  [['resistive 0°',0],['inductive 53°',53],['capacitive −53°',-53],['pure L +90°',90]].forEach(a=>W.button(row,a[0],()=>{ph.set(a[1]);upd();}));
  const ro=W.readouts(right,[{k:'P',label:'P = VI cos φ',cls:'cg'},{k:'Q',label:'Q = VI sin φ',cls:'cy'},{k:'S',label:'S = VI',cls:'cp'},{k:'pf',label:'power factor',cls:'cv'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function upd(){
    const v=V.get(),i=I.get(),f=ph.get(),c=Math.cos(f*rad),s=Math.sin(f*rad);
    const S=v*i,Pw=S*c,Q=S*s;
    plot.clear();
    const N=360,pts=[],pv=[],pi_=[];
    for(let n=0;n<=N;n++){const x=720*n/N;const a=x*rad;pts.push([x,c-Math.cos(2*a-f*rad)]);pv.push([x,Math.sin(a)*.9]);pi_.push([x,Math.sin(a-f*rad)*.9]);}
    plot.path(pv,'sm thin');plot.path(pi_,'sm thin dash');
    plot.area(pts.map(q=>[q[0],Math.max(q[1],0)]),0,'fillp');
    plot.area(pts.map(q=>[q[0],Math.min(q[1],0)]),0,'fillg');
    plot.path(pts,'sp');
    plot.hline(c,'sy dash');
    plot.text(14,2.45,'dashed line = average power = cos φ = '+fmt(c,3)+'  (× V·I)','s ty','start');
    // triangle
    svg.innerHTML='';
    const Lh=170,k=Lh/Math.max(S,1e-9),ox=60,oy=120;
    const px=Pw*k,py=-Q*k;
    W.arrowPx(svg,ox,oy,ox+px,oy,'sg','fg',10);
    W.arrowPx(svg,ox+px,oy,ox+px,oy+py,'sy','fy',10);
    W.arrowPx(svg,ox,oy,ox+px,oy+py,'sp','fp',11);
    T(svg,ox+px/2,oy+(Q>=0?20:-8),'P = '+eng(Pw,'W'),'s b tg','middle');
    T(svg,ox+px+8,oy+py/2+4,'Q = '+eng(Q,'var'),'s b ty','start');
    T(svg,ox+px/2-8,oy+py/2+(Q>=0?-10:20),'S = '+eng(S,'VA'),'s b tp','end');
    if(Math.abs(f)>2&&Math.abs(f)<89)arc(svg,ox,oy,30,0,f,'sm');
    T(svg,ox,16,'Power triangle','s b','start');
    ro.set('P',eng(Pw,'W'));ro.set('Q',eng(Q,'var'));ro.set('S',eng(S,'VA'));
    ro.set('pf',fmt(Math.abs(c),3)+(Math.abs(f)<1?'':(f>0?' lagging':' leading')));
    msg.innerHTML=Math.abs(f)<1?'Purely resistive: p(t) never dips below zero and all of the apparent power is real power.':
      Math.abs(f)>=89?'Purely reactive: p(t) is symmetric about zero, the average power is 0 and all of S is reactive.':
      (f>0?'Inductive load: current <b>lags</b>, Q is positive, power factor is <b>lagging</b>.':'Capacitive load: current <b>leads</b>, Q is negative, power factor is <b>leading</b>.')+' The green dips are energy returned to the source.';
  }
  upd();
};

/* ================= power factor correction ================= */
Widgets['l2-pfc']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,320);
  const Pk=W.slider(ctrl,{label:'Real power P',min:1,max:100,step:1,value:5,fmt:v=>v.toFixed(0)+' kW',onInput:upd});
  const Vs=W.slider(ctrl,{label:'Supply voltage V (RMS)',min:100,max:440,step:10,value:230,fmt:v=>v.toFixed(0)+' V',onInput:upd});
  const Fs=W.slider(ctrl,{label:'Frequency f',min:50,max:60,step:10,value:50,fmt:v=>v.toFixed(0)+' Hz',onInput:upd});
  const P1=W.slider(ctrl,{label:'Present PF (lagging)',min:.3,max:.95,step:.01,value:.6,fmt:v=>W.fix(v,2),onInput:upd});
  const P2=W.slider(ctrl,{label:'Target PF (lagging)',min:.7,max:1,step:.01,value:.95,fmt:v=>W.fix(v,2),onInput:upd});
  const ro=W.readouts(right,[{k:'Q1',label:'Q before',cls:'cr'},{k:'Q2',label:'Q after',cls:'cg'},{k:'QC',label:'capacitor Q_C',cls:'cpu'},{k:'C',label:'capacitance C',cls:'cv'},{k:'I1',label:'source current before'},{k:'I2',label:'source current after',cls:'cg'},{k:'S1',label:'S before'},{k:'S2',label:'S after'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function upd(){
    const P=Pk.get()*1000,V=Vs.get(),w=2*PI*Fs.get(),pf1=P1.get(),pf2=P2.get();
    const t1=Math.tan(Math.acos(pf1)),t2=Math.tan(Math.acos(pf2));
    const Q1=P*t1,Q2=P*t2,QC=Q1-Q2,Cc=QC/(w*V*V);
    const S1=P/pf1,S2=P/pf2,I1=S1/V,I2=S2/V;
    svg.innerHTML='';
    const k=Math.min(360/(P/1000),230/Math.max(Q1/1000,.01)),ox=40,oy=272,kk=k/1000*1;
    const px=P*kk,q1=Q1*kk,q2=Q2*kk;
    T(svg,ox,18,'Power triangle (before and after)','s b','start');
    W.arrowPx(svg,ox,oy,ox+px,oy,'sg','fg',10);
    if(QC>0){
      W.arrowPx(svg,ox+px,oy-q2,ox+px,oy-q1,'spu','fpu',10);
    }
    W.arrowPx(svg,ox+px,oy,ox+px,oy-Math.min(q1,q2),'sg thin','fg',8);
    W.arrowPx(svg,ox,oy,ox+px,oy-q1,'sr','fr',11);
    W.arrowPx(svg,ox,oy,ox+px,oy-q2,'sg','fg',11);
    arc(svg,ox,oy,34,0,Math.atan2(q1,px)*deg,'sr');
    arc(svg,ox,oy,52,0,Math.atan2(q2,px)*deg,'sg');
    T(svg,ox+px/2,oy+20,'P = '+fmt(P/1000,3)+' kW (unchanged)','s b tg','middle');
    T(svg,ox,38,'φ₁ = '+fmt(Math.acos(pf1)*deg,3)+'°  (PF '+W.fix(pf1,2)+')','s b tr','start');
    T(svg,ox,56,'φ₂ = '+fmt(Math.acos(pf2)*deg,3)+'°  (PF '+W.fix(pf2,2)+')','s b tg','start');
    T(svg,ox+px+10,oy-q1+4,'Q₁ = '+fmt(Q1/1000,3)+' kvar','s b tr','start');
    if(QC>0)T(svg,ox+px+10,oy-(q1+q2)/2+4,'Q_C = '+fmt(QC/1000,3)+' kvar','s b tpu','start');
    T(svg,ox+px+10,oy-q2/2+4,'Q₂ = '+fmt(Q2/1000,3)+' kvar','s b tg','start');
    ro.set('Q1',fmt(Q1/1000,3)+' kvar');ro.set('Q2',fmt(Q2/1000,3)+' kvar');
    if(QC<=0){ro.set('QC','—');ro.set('C','—');}else{ro.set('QC',fmt(QC/1000,3)+' kvar');ro.set('C',fmt(Cc*1e6,3)+' µF');}
    ro.set('I1',fmt(I1,3)+' A');ro.set('I2',fmt(I2,3)+' A');ro.set('S1',fmt(S1/1000,3)+' kVA');ro.set('S2',fmt(S2/1000,3)+' kVA');
    msg.innerHTML=QC<=0?'The target power factor must be <b>higher</b> than the present one. Raise the target or lower the present PF.':
      'Add <b>'+fmt(Cc*1e6,3)+' µF</b> in parallel with the load. The source current falls by <b>'+fmt(100*(1-I2/I1),3)+'%</b> ('+fmt(I1,3)+' A → '+fmt(I2,3)+' A) while the load still receives the same '+fmt(P/1000,3)+' kW.';
  }
  upd();
};

/* ================= parallel RLC ================= */
Widgets['l2-parallel']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,500,460);
  const R=W.slider(ctrl,{label:'Resistance R',min:5,max:100,step:1,value:25,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const L=W.slider(ctrl,{label:'Inductance L',min:5,max:200,step:1,value:40,fmt:v=>v.toFixed(0)+' mH',onInput:draw});
  const C=W.slider(ctrl,{label:'Capacitance C',min:5,max:200,step:1,value:20,fmt:v=>v.toFixed(0)+' µF',onInput:draw});
  const F=W.slider(ctrl,{label:'Frequency f',min:20,max:400,step:1,value:159,fmt:v=>v.toFixed(0)+' Hz',onInput:draw});
  const ro=W.readouts(right,[{k:'G',label:'G = 1/R',cls:'cg'},{k:'BL',label:'B_L = 1/ωL',cls:'cr'},{k:'BC',label:'B_C = ωC',cls:'cpu'},{k:'Y',label:'admittance Y'},{k:'Z',label:'impedance Z',cls:'cv'},{k:'IR',label:'I_R',cls:'cg'},{k:'IL',label:'I_L',cls:'cr'},{k:'IC',label:'I_C',cls:'cpu'},{k:'IT',label:'total I',cls:'ci'},{k:'pf',label:'power factor'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const r=R.get(),l=L.get()/1000,c=C.get()*1e-6,fr=F.get(),w=2*PI*fr,V=100;
    const G=1/r,BL=1/(w*l),BC=w*c,B=BC-BL,Ym=Math.hypot(G,B),phI=Math.atan2(B,G)*deg; // angle of I relative to V
    const IR=V*G,IL=V*BL,IC=V*BC,IT=V*Ym,phi=-phI; // phi = angle of Z = angle by which V leads I
    svg.innerHTML='';
    phasorPanel(svg,{H:IR,v1:-IL,v2:IC,title:'Current phasors  (voltage is the reference)',ref:{t:'V',c:'v'},
      nm:{H:'I_R',1:'I_L',2:'I_C',T:'I'},cs:{H:'g',1:'r',2:'p',T:'i'},
      lines:[{s:'I_R = '+fmt(IR,3)+' A',c:'g'},{s:'I_L = '+fmt(IL,3)+' A',c:'r'},{s:'I_C = '+fmt(IC,3)+' A',c:'p'},{s:'I = '+fmt(IT,3)+' A',c:'i'},{s:'φ = '+fmt(phi,3)+'°',c:'y'}]});
    triPanel(svg,300,{A:G,Bv:B,title:'Admittance triangle  (siemens)',nm:{A:'G = '+fmt(G,3),B:'B = '+fmt(B,3),H:'|Y| = '+fmt(Ym,3)},
      cs:{A:'g',B:B>=0?'p':'r',H:'v'},foot:'B = B_C − B_L = '+fmt(BC,3)+' − '+fmt(BL,3)+' = '+fmt(B,3)+' S   ·   Y = G + jB   ·   Z = 1/Y'});
    ro.set('G',fmt(G,3)+' S');ro.set('BL',fmt(BL,3)+' S');ro.set('BC',fmt(BC,3)+' S');ro.set('Y',fmt(Ym,3)+' ∠ '+fmt(phI,3)+'° S');
    ro.set('Z',fmt(1/Ym,3)+' ∠ '+fmt(phi,3)+'° Ω');
    ro.set('IR',fmt(IR,3)+' A');ro.set('IL',fmt(IL,3)+' A');ro.set('IC',fmt(IC,3)+' A');ro.set('IT',fmt(IT,3)+' A');
    ro.set('pf',fmt(Math.cos(phI*rad),3)+(Math.abs(B)<1e-6*Ym?'':(B<0?' lagging':' leading')));
    let s;
    if(Math.abs(B)<0.02*Ym)s='<b>Parallel resonance</b> (B<sub>L</sub> ≈ B<sub>C</sub>): I<sub>L</sub> and I<sub>C</sub> cancel, so the total current is smallest and equals I<sub>R</sub> alone. Compare this with series resonance, where the current is largest.';
    else if(B<0)s='<b>Inductive</b> (I<sub>L</sub> > I<sub>C</sub>): the total current <b>lags</b> the voltage by '+fmt(-phI,3)+'°.';
    else s='<b>Capacitive</b> (I<sub>C</sub> > I<sub>L</sub>): the total current <b>leads</b> the voltage by '+fmt(phI,3)+'°.';
    if(Math.max(IL,IC)>IT*1.02)s+=' Notice the branch current '+(IL>=IC?'I<sub>L</sub>':'I<sub>C</sub>')+' ('+fmt(Math.max(IL,IC),3)+' A) is larger than the total ('+fmt(IT,3)+' A).';
    msg.innerHTML=s;
  }
  draw();
};
})();
