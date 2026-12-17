/* Lecture 1 widgets */
(function(){
'use strict';
const PI=Math.PI, rad=PI/180;

/* ================= generator ================= */
Widgets['l1-generator']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,400,240); svg.style.marginBottom='.7rem';
  const plot=new W.Plot(left,{w:560,h:200,xmin:0,xmax:720,ymin:-1.35,ymax:1.35,xticks:[0,90,180,270,360,450,540,630,720],yticks:[-1,0,1],xlabel:'coil angle θ = ωt  (degrees)',ml:40,mt:10,mb:34});
  const cx=200,cy=120,R=64;
  // magnet poles
  svg.appendChild(W.sv('rect',{x:4,y:14,width:28,height:212,rx:6,style:'fill:var(--r);fill-opacity:.22;stroke:var(--r);stroke-width:1.5'}));
  svg.appendChild(W.sv('rect',{x:368,y:14,width:28,height:212,rx:6,style:'fill:var(--i);fill-opacity:.22;stroke:var(--i);stroke-width:1.5'}));
  svg.appendChild(W.sv('text',{x:18,y:126,'text-anchor':'middle',class:'b tr',text:'N'}));
  svg.appendChild(W.sv('text',{x:382,y:126,'text-anchor':'middle',class:'b ti',text:'S'}));
  const flines=[];
  for(let k=-4;k<=4;k++){
    const y=cy+k*22;
    const ln=W.sv('line',{x1:34,y1:y,x2:358,y2:y,class:'sm'});
    const ah=W.sv('polygon',{points:`365,${y} 355,${y-4} 355,${y+4}`,class:'fm'});
    svg.appendChild(ln);svg.appendChild(ah);flines.push({k:k,ln:ln,ah:ah,y:y});
  }
  svg.appendChild(W.sv('circle',{cx:cx,cy:cy,r:R,class:'grd'}));
  svg.appendChild(W.sv('text',{x:200,y:12,'text-anchor':'middle',class:'s m',text:'B  →'}));
  const coil=W.sv('line',{class:'wt',x1:0,y1:0,x2:0,y2:0});
  const sa=W.sv('circle',{r:9,class:'bx'}),sb=W.sv('circle',{r:9,class:'bx'});
  const ga=W.sv('g'),gb=W.sv('g'),gn=W.sv('g');
  [coil,sa,sb,ga,gb,gn].forEach(e=>svg.appendChild(e));
  svg.appendChild(W.sv('circle',{cx:cx,cy:cy,r:3.5,class:'fw'}));

  const ro=W.readouts(right,[{k:'th',label:'angle θ'},{k:'ph',label:'flux Φ/Φm',cls:'ci'},{k:'e',label:'emf e/Em',cls:'cv'},{k:'em',label:'peak Em (B=0.5T, A=0.02m²)'}]);
  const speed=W.slider(ctrl,{label:'Slow-motion',min:.05,max:1,step:.05,value:.3,fmt:v=>W.trim(v,2)+' rev/s'});
  const Ns=W.slider(ctrl,{label:'Turns N',min:1,max:500,step:1,value:100,fmt:v=>v.toFixed(0),onInput:()=>refresh()});
  const fs=W.slider(ctrl,{label:'Frequency',min:10,max:100,step:1,value:50,fmt:v=>v.toFixed(0)+' Hz',onInput:()=>refresh()});
  const bt=W.el('div',{style:'display:flex;gap:.5rem;flex-wrap:wrap'});ctrl.appendChild(bt);
  let th=30;
  const anim=W.animate(body,(dt)=>{th=(th+dt*speed.get()*360)%720;draw();});
  W.playPause(bt,anim);
  right.appendChild(W.el('p',{class:'note',style:'margin-top:.6rem',html:'Cyan field lines = the lines that <b>pass through</b> the coil. Their number is the flux. The coil edge-on to the field catches <b>no</b> lines (flux 0) but is sweeping across them fastest (maximum voltage).'}));
  W.legend(left,[{color:'var(--i)',text:'flux  Φ ∝ cos θ'},{color:'var(--v)',text:'emf  e ∝ sin θ  (slope of the flux curve)'}]);

  function refresh(){const Em=Ns.get()*0.5*0.02*2*PI*fs.get();ro.set('em',W.trim(Em,4)+' V');draw();}
  function draw(){
    const t=th*rad,pa=PI/2+t;
    const ax=cx+R*Math.cos(pa),ay=cy-R*Math.sin(pa),bx=2*cx-ax,by=2*cy-ay;
    coil.setAttribute('x1',ax);coil.setAttribute('y1',ay);coil.setAttribute('x2',bx);coil.setAttribute('y2',by);
    sa.setAttribute('cx',ax);sa.setAttribute('cy',ay);sb.setAttribute('cx',bx);sb.setAttribute('cy',by);
    ga.innerHTML='';gb.innerHTML='';gn.innerHTML='';
    ga.appendChild(W.sv('circle',{cx:ax,cy:ay,r:2.8,class:'fw'}));
    gb.appendChild(W.sv('line',{x1:bx-4.5,y1:by-4.5,x2:bx+4.5,y2:by+4.5,class:'w thin'}));
    gb.appendChild(W.sv('line',{x1:bx-4.5,y1:by+4.5,x2:bx+4.5,y2:by-4.5,class:'w thin'}));
    W.arrowPx(gn,cx,cy,cx+46*Math.cos(t),cy-46*Math.sin(t),'sg thin','fg',8);
    gn.appendChild(W.sv('text',{x:cx+56*Math.cos(t),y:cy-56*Math.sin(t)+4,'text-anchor':'middle',class:'s tg b',text:'n'}));
    const half=R*Math.abs(Math.cos(t));
    flines.forEach(l=>{const on=Math.abs(l.y-cy)<=half+0.5;l.ln.setAttribute('class',on?'si':'sm');l.ah.setAttribute('class',on?'fi':'fm');});
    // plot
    plot.clear();
    const pts1=[],pts2=[];for(let a=0;a<=720;a+=6){pts1.push([a,Math.cos(a*rad)]);pts2.push([a,Math.sin(a*rad)]);}
    plot.path(pts1,'si');plot.path(pts2,'sv');
    plot.vline(th,'sy thin');
    plot.dot(th,Math.cos(t),'fi',5);plot.dot(th,Math.sin(t),'fv',5);
    ro.set('th',W.fix(th%360,0)+'°');ro.set('ph',W.fix(Math.cos(t),2));ro.set('e',W.fix(Math.sin(t),2));
  }
  refresh();
};

/* ================= sine explorer ================= */
Widgets['l1-sine']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:290,xmin:0,xmax:40,ymin:-10.5,ymax:10.5,xlabel:'time t  (ms)',ylabel:'v  (V)',xn:8,yticks:[-10,-5,0,5,10],ml:50});
  const Vm=W.slider(ctrl,{label:'Amplitude V<sub>m</sub>',min:1,max:10,step:.5,value:8,fmt:v=>W.trim(v,3)+' V',onInput:upd});
  const f=W.slider(ctrl,{label:'Frequency f',min:10,max:100,step:1,value:50,fmt:v=>v.toFixed(0)+' Hz',onInput:upd});
  const ph=W.slider(ctrl,{label:'Phase θ',min:-180,max:180,step:5,value:60,fmt:v=>v.toFixed(0)+'°',onInput:upd});
  const ref=W.el('label',{style:'display:flex;gap:.5rem;align-items:center;font-size:.88rem;color:var(--muted)'});
  const cb=W.el('input',{type:'checkbox',checked:'checked'});cb.addEventListener('change',upd);ref.appendChild(cb);ref.appendChild(document.createTextNode('Show reference  sin ωt'));ctrl.appendChild(ref);
  const ro=W.readouts(right,[{k:'T',label:'period T'},{k:'w',label:'angular frequency ω (rad/s)'},{k:'v0',label:'v(0)'},{k:'dt',label:'time shift'},{k:'pp',label:'peak-to-peak'},{k:'rms',label:'RMS'}]);
  const verdict=W.el('div',{class:'verdict'});right.appendChild(verdict);
  W.legend(left,[{color:'var(--v)',text:'v(t) = Vm sin(ωt + θ)'},{color:'var(--faint)',text:'reference'}]);
  function upd(){
    const A=Vm.get(),fr=f.get(),th=ph.get(),w=2*PI*fr;
    plot.clear();
    const N=400;
    if(cb.checked){const p=[];for(let k=0;k<=N;k++){const t=40*k/N;p.push([t,A*Math.sin(w*t/1000)]);}plot.path(p,'sm');}
    const p=[];for(let k=0;k<=N;k++){const t=40*k/N;p.push([t,A*Math.sin(w*t/1000+th*rad)]);}
    plot.path(p,'sv');
    const T=1000/fr;
    // mark period of the shifted wave: first rising zero crossing
    let t0=-th/360*T; while(t0<0)t0+=T; while(t0>=T)t0-=T;
    plot.dot(t0,0,'fy',4.5);
    plot.dot(T/4-th/360*T>=0?T/4-th/360*T:(T/4-th/360*T)+T,A,'fp',4.5);
    ro.set('T',W.trim(T,4)+' ms');ro.set('w',W.trim(w,4));ro.set('v0',W.trim(A*Math.sin(th*rad),3)+' V');
    const dt=th/360*T;ro.set('dt',(dt>=0?'−':'+')+W.trim(Math.abs(dt),3)+' ms');
    ro.set('pp',W.trim(2*A,3)+' V');ro.set('rms',W.trim(A/Math.SQRT2,3)+' V');
    verdict.innerHTML=th===0?'In phase with the reference.':(th>0?`<b>Leads</b> the reference by ${th}°: it reaches each point ${W.trim(Math.abs(dt),3)} ms <i>earlier</i> (curve shifted left).`:`<b>Lags</b> the reference by ${-th}°: it reaches each point ${W.trim(Math.abs(dt),3)} ms <i>later</i> (curve shifted right).`)+(Math.abs(th)===180?' (180° = upside-down.)':'');
  }
  upd();
};

/* ================= RMS explorer ================= */
Widgets['l1-rms']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const top=new W.Plot(left,{w:600,h:170,xmin:0,xmax:2,ymin:-1.4,ymax:2.9,xticks:[0,.5,1,1.5,2],xfmt:v=>v+'T',yticks:[-1,0,1,2],ml:40,mt:8,mb:24,ylabel:'v'});
  top.svg.style.marginBottom='.6rem';
  const bot=new W.Plot(left,{w:600,h:170,xmin:0,xmax:2,ymin:0,ymax:6.2,xticks:[0,.5,1,1.5,2],xfmt:v=>v+'T',yticks:[0,1,2,3,4,5,6],ml:40,mt:8,mb:30,ylabel:'v²',xlabel:'time (in periods)'});
  const names={sine:'Sine',full:'Full-wave rectified',half:'Half-wave rectified',square:'Square',tri:'Triangular',dc:'Sine + DC offset'};
  const seg=W.seg(ctrl,Object.keys(names).map(k=>({k:k,t:names[k]})),'sine',upd);
  seg.el.style.flexWrap='wrap';
  const off=W.slider(ctrl,{label:'DC offset',min:0,max:1.2,step:.05,value:.5,fmt:v=>W.trim(v,2)+' Vm',onInput:upd});
  const ro=W.readouts(right,[{k:'mean',label:'mean (DC value)'},{k:'avg',label:'mean of |v|'},{k:'rms',label:'RMS',cls:'cv'},{k:'ff',label:'form factor'},{k:'cf',label:'crest factor'},{k:'pk',label:'peak'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const fns={
    sine:x=>Math.sin(2*PI*x),
    full:x=>Math.abs(Math.sin(2*PI*x)),
    half:x=>Math.max(0,Math.sin(2*PI*x)),
    square:x=>((x%1)+1)%1<.5?1:-1,
    tri:x=>(2/PI)*Math.asin(Math.sin(2*PI*x)),
    dc:x=>off.get()+Math.sin(2*PI*x)
  };
  function upd(){
    const k=seg.get(),fn=fns[k];
    off.el.style.opacity=k==='dc'?1:.35;
    const N=4000;let s=0,sa=0,s2=0,pk=0;
    for(let i=0;i<N;i++){const v=fn((i+.5)/N);s+=v;sa+=Math.abs(v);s2+=v*v;pk=Math.max(pk,Math.abs(v));}
    const z0=x=>Math.abs(x)<1e-9?0:x;
    const mean=z0(s/N),avg=sa/N,ms=s2/N,rms=Math.sqrt(ms);
    top.clear();bot.clear();
    const pts=[],sq=[];for(let i=0;i<=800;i++){const x=2*i/800;const v=fn(x);pts.push([x,v]);sq.push([x,v*v]);}
    top.fnArea(x=>fn(x),0,2,0,'fillv',400);
    top.path(pts,'sv');top.hline(mean,'sy dash');top.text(.03,2.55,'dashed line = mean = '+W.trim(mean,3)+' Vm','s ty');
    bot.area(sq,0,'fillp');bot.path(sq,'sp');
    bot.hline(ms,'sy');bot.text(.03,5.55,'solid line = mean of v² = '+W.trim(ms,3)+'   →   RMS = √'+W.trim(ms,3)+' = '+W.trim(rms,3)+' Vm','s ty');
    ro.set('mean',W.trim(mean,3)+' Vm');ro.set('avg',W.trim(avg,3)+' Vm');ro.set('rms',W.trim(rms,3)+' Vm');
    ro.set('ff',W.trim(rms/avg,3));ro.set('cf',W.trim(pk/rms,3));ro.set('pk',W.trim(pk,3)+' Vm');
    const tip={sine:'Averaging a full sine gives 0, so we quote the half-cycle value 0.637 Vm. RMS is 0.707 Vm.',full:'Rectifying makes the full-cycle mean equal to the half-cycle average of a sine: 0.637 Vm. RMS is unchanged: squaring hides the sign.',half:'Half the time at zero: mean falls to 0.318 Vm and mean-square halves, so RMS = Vm/2 = 0.5 Vm.',square:'Always at ±Vm so v² = Vm² constantly: RMS = Vm, form factor 1.',tri:'RMS = Vm/√3 = 0.577 Vm. Compare with a sine of the same peak: 0.707 Vm.',dc:'RMS² = DC² + (AC RMS)²: here '+W.trim(off.get(),2)+'² + 0.5 = '+W.trim(off.get()*off.get()+.5,3)+'. The mean is the DC offset.'}[k];
    msg.textContent=tip;
  }
  upd();
};

/* ================= phasors ================= */
Widgets['l1-phasor']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,380,300);svg.style.marginBottom='.7rem';
  const plot=new W.Plot(left,{w:560,h:210,xmin:0,xmax:360,ymin:-1,ymax:1,xticks:[0,90,180,270,360],yticks:[-1,0,1],yfmt:v=>'',xlabel:'ωt  (degrees)',ml:20,mt:10,mb:34});
  const A1=W.slider(ctrl,{label:'|V₁|',min:0,max:10,step:.5,value:8,fmt:v=>W.trim(v,3),onInput:()=>draw()});
  const P1=W.slider(ctrl,{label:'∠ V₁',min:-180,max:180,step:5,value:0,fmt:v=>v.toFixed(0)+'°',onInput:()=>draw()});
  const A2=W.slider(ctrl,{label:'|V₂|',min:0,max:10,step:.5,value:6,fmt:v=>W.trim(v,3),onInput:()=>draw()});
  const P2=W.slider(ctrl,{label:'∠ V₂',min:-180,max:180,step:5,value:90,fmt:v=>v.toFixed(0)+'°',onInput:()=>draw()});
  const cx=150,cy=150;
  const ro=W.readouts(right,[{k:'s',label:'V₁ + V₂ (phasor)',cls:'cp'},{k:'r',label:'rectangular'}]);
  const spd=W.slider(ctrl,{label:'Spin speed',min:.02,max:.6,step:.02,value:.12,fmt:v=>W.trim(v,2)+' rev/s'});
  const bt=W.el('div',{style:'display:flex;gap:.5rem;flex-wrap:wrap'});ctrl.appendChild(bt);
  let wt=20;
  const anim=W.animate(body,(dt)=>{wt=(wt+dt*spd.get()*360)%360;draw();});
  W.playPause(bt,anim);
  W.legend(left,[{color:'var(--v)',text:'v₁'},{color:'var(--i)',text:'v₂'},{color:'var(--p)',text:'v₁ + v₂'}]);
  function draw(){
    const a1=A1.get(),a2=A2.get(),p1=P1.get(),p2=P2.get();
    const z1=W.C.polar(a1,p1),z2=W.C.polar(a2,p2),zs=z1.add(z2);
    const k=125/Math.max(a1+a2,2);
    const X=z=>cx+z.re*k,Y=z=>cy-z.im*k;
    svg.innerHTML='';
    // axes
    W.arrowPx(svg,20,cy,300,cy,'ax','fm',8);W.arrowPx(svg,cx,285,cx,12,'ax','fm',8);
    svg.appendChild(W.sv('circle',{cx:cx,cy:cy,r:a1*k,class:'grd'}));
    const r1=W.C.polar(a1,p1+wt),r2=W.C.polar(a2,p2+wt),rs=r1.add(r2);
    // shadows
    const drop=(z,cls,fc)=>{svg.appendChild(W.sv('line',{x1:X(z),y1:Y(z),x2:cx,y2:Y(z),class:cls+' dash thin'}));svg.appendChild(W.sv('circle',{cx:cx,cy:Y(z),r:4,class:fc}));};
    drop(r1,'sv','fv');drop(rs,'sp','fp');
    W.arrowPx(svg,cx,cy,X(r1),Y(r1),'sv','fv',10);
    W.arrowPx(svg,X(r1),Y(r1),X(rs),Y(rs),'si','fi',10);
    W.arrowPx(svg,cx,cy,X(rs),Y(rs),'sp','fp',11);
    svg.appendChild(W.sv('text',{x:X(r1)+6,y:Y(r1)-6,class:'s tv b',text:'V₁'}));
    svg.appendChild(W.sv('text',{x:X(rs)+6,y:Y(rs)-6,class:'s tp b',text:'V₁+V₂'}));
    svg.appendChild(W.sv('text',{x:300,y:cy+16,class:'s m','text-anchor':'end',text:'Re'}));
    svg.appendChild(W.sv('text',{x:cx+8,y:16,class:'s m',text:'Im'}));
    plot.clear();
    const w1=[],w2=[],ws=[];
    for(let a=0;a<=360;a+=4){w1.push([a,a1*Math.sin((a+p1)*rad)/Math.max(a1+a2,2)]);w2.push([a,a2*Math.sin((a+p2)*rad)/Math.max(a1+a2,2)]);ws.push([a,(a1*Math.sin((a+p1)*rad)+a2*Math.sin((a+p2)*rad))/Math.max(a1+a2,2)]);}
    plot.path(w1,'sv');plot.path(w2,'si');plot.path(ws,'sp');
    plot.vline(wt,'sy thin');
    const m=Math.max(a1+a2,2);
    plot.dot(wt,a1*Math.sin((wt+p1)*rad)/m,'fv',4.5);plot.dot(wt,a2*Math.sin((wt+p2)*rad)/m,'fi',4.5);plot.dot(wt,(a1*Math.sin((wt+p1)*rad)+a2*Math.sin((wt+p2)*rad))/m,'fp',5.5);
    ro.set('s',W.trim(zs.abs(),4)+' ∠ '+W.trim(zs.argDeg(),4)+'°');ro.set('r',zs.rect(3));
  }
  draw();
};

/* ================= Argand playground ================= */
Widgets['l1-argand']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const Wd=480,Ht=380,cx=150,cy=190,k=40;
  const RE0=-3.5,RE1=8,IM=4.5;
  const svg=W.canvas(left,Wd,Ht);svg.style.touchAction='none';svg.style.cursor='crosshair';
  let z=new W.C(3,4),ghost=null;
  const X=x=>cx+x*k,Y=y=>cy-y*k;
  const ro=W.readouts(right,[{k:'rect',label:'rectangular'},{k:'pol',label:'polar',cls:'cv'}]);
  const msg=W.el('div',{class:'verdict',style:'display:none'});
  const btns=W.el('div',{style:'display:flex;gap:.4rem;flex-wrap:wrap'});ctrl.appendChild(btns);
  const inside=a=>a.re>=RE0&&a.re<=RE1&&Math.abs(a.im)<=IM;
  function op(name,fn){W.button(btns,name,()=>{
    const n=fn(z);
    if(!inside(n)){msg.style.display='';msg.textContent='That result would fall off the grid. Press reset (or ÷ 2) and try again.';return;}
    msg.style.display='none';ghost=z;z=n;draw();});}
  op('× j',a=>a.mul(new W.C(0,1)));op('× (−j)',a=>a.mul(new W.C(0,-1)));op('conjugate',a=>a.conj());op('1 / z',a=>a.abs()<.05?a:a.inv());op('× 2',a=>a.scale(2));op('÷ 2',a=>a.scale(.5));
  W.button(btns,'reset',()=>{ghost=null;msg.style.display='none';z=new W.C(3,4);draw();});
  right.appendChild(W.el('p',{class:'note',style:'margin-top:.7rem',html:'Try: press <b>× j</b> four times. Multiply by <b>conjugate</b>: the angle flips sign. <b>1/z</b> flips the angle and inverts the length. The faint arrow is where z was before.'}));
  right.appendChild(msg);
  function pos(e){const r=svg.getBoundingClientRect();const x=(e.clientX-r.left)/r.width*Wd,y=(e.clientY-r.top)/r.height*Ht;
    return new W.C(Math.max(RE0,Math.min(RE1,Math.round((x-cx)/k*4)/4)),Math.max(-IM,Math.min(IM,Math.round((cy-y)/k*4)/4)));}
  let drag=false;
  svg.addEventListener('pointerdown',e=>{drag=true;svg.setPointerCapture(e.pointerId);ghost=null;msg.style.display='none';z=pos(e);draw();});
  svg.addEventListener('pointermove',e=>{if(drag){z=pos(e);draw();}});
  svg.addEventListener('pointerup',()=>{drag=false;});
  function draw(){
    svg.innerHTML='';
    for(let i=Math.ceil(RE0);i<=RE1;i++){svg.appendChild(W.sv('line',{x1:X(i),y1:10,x2:X(i),y2:Ht-10,class:'gr'}));}
    for(let j=-4;j<=4;j++){svg.appendChild(W.sv('line',{x1:10,y1:Y(j),x2:Wd-10,y2:Y(j),class:'gr'}));}
    W.arrowPx(svg,8,cy,Wd-6,cy,'ax','fm',8);W.arrowPx(svg,cx,Ht-6,cx,6,'ax','fm',8);
    svg.appendChild(W.sv('text',{x:Wd-12,y:cy-9,class:'s m b','text-anchor':'end',text:'Re'}));svg.appendChild(W.sv('text',{x:cx+9,y:18,class:'s m b',text:'Im'}));
    for(let i=Math.ceil(RE0);i<=RE1;i++){if(i&&i<RE1)svg.appendChild(W.sv('text',{x:X(i),y:cy+15,class:'s m','text-anchor':'middle',text:i}));}
    for(let j=-4;j<=4;j++){if(j)svg.appendChild(W.sv('text',{x:cx-6,y:Y(j)+4,class:'s m','text-anchor':'end',text:j+'j'}));}
    if(ghost)W.arrowPx(svg,cx,cy,X(ghost.re),Y(ghost.im),'sm dash','fm',8);
    svg.appendChild(W.sv('line',{x1:X(z.re),y1:cy,x2:X(z.re),y2:Y(z.im),class:'sm dash'}));
    svg.appendChild(W.sv('line',{x1:cx,y1:Y(z.im),x2:X(z.re),y2:Y(z.im),class:'sm dash'}));
    W.arrowPx(svg,cx,cy,X(z.re),Y(z.im),'sy','fy',11);
    const r=z.abs(),th=z.arg();
    if(r>.2){const R=.55*k;const a=th,x2=cx+R*Math.cos(a),y2=cy-R*Math.sin(a);svg.appendChild(W.sv('path',{d:`M${cx+R} ${cy} A${R} ${R} 0 ${Math.abs(a)>PI?1:0} ${a>0?0:1} ${x2} ${y2}`,class:'sg thin'}));}
    svg.appendChild(W.sv('circle',{cx:X(z.re),cy:Y(z.im),r:6,class:'fy'}));
    svg.appendChild(W.sv('text',{x:X(z.re)+10,y:Y(z.im)+(z.im>=0?-8:16),class:'s b ty',text:'z = '+z.rect(3)}));
    ro.set('rect',z.rect(3));ro.set('pol',z.polarStr(4));
  }
  draw();
};

/* ================= complex calculator ================= */
Widgets['l1-ccalc']=function(body){
  const g=W.el('div',{style:'display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem;align-items:end'});
  body.appendChild(g);
  const mk=(lab,val)=>{const i=W.el('input',{type:'number',step:'any',value:val,style:'width:100%;background:var(--surface);border:1px solid var(--border);color:var(--text);border-radius:8px;padding:.4rem .5rem;font:inherit'});g.appendChild(W.el('label',{style:'font-size:.8rem;color:var(--muted)'},[lab,i]));i.addEventListener('input',calc);return i;};
  const a1=mk('z₁ real',6),b1=mk('z₁ imaginary (j·)',8),a2=mk('z₂ real',3),b2=mk('z₂ imaginary (j·)',-4);
  const sel=W.el('select',{style:'width:100%;background:var(--surface);border:1px solid var(--border);color:var(--text);border-radius:8px;padding:.45rem;font:inherit'});
  [['+','z₁ + z₂'],['-','z₁ − z₂'],['*','z₁ × z₂'],['/','z₁ ÷ z₂']].forEach(o=>sel.appendChild(W.el('option',{value:o[0],text:o[1]})));
  sel.addEventListener('change',calc);g.appendChild(W.el('label',{style:'font-size:.8rem;color:var(--muted)'},['operation',sel]));
  const ro=W.readouts(body,[{k:'z1',label:'z₁ polar'},{k:'z2',label:'z₂ polar'},{k:'rr',label:'result (rect)',cls:'cv'},{k:'rp',label:'result (polar)',cls:'cv'}]);
  function calc(){
    const z1=new W.C(+a1.value||0,+b1.value||0),z2=new W.C(+a2.value||0,+b2.value||0);
    let r;switch(sel.value){case '+':r=z1.add(z2);break;case '-':r=z1.sub(z2);break;case '*':r=z1.mul(z2);break;default:r=z2.abs()===0?null:z1.div(z2);}
    ro.set('z1',z1.polarStr(4));ro.set('z2',z2.polarStr(4));
    if(!r){ro.set('rr','undefined');ro.set('rp','÷ 0');return;}
    ro.set('rr',r.rect(4));ro.set('rp',r.polarStr(4));
  }
  calc();
};
})();
