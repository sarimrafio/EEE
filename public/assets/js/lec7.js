/* Lecture 7 widgets: RC filters (Bode view), RLC band-pass / band-stop, Bode builder */
(function(){
'use strict';
const PI=Math.PI, L10=Math.log10;
const fmt=(x,d)=>W.trim(x,d||3);
const eng=(x,u)=>W.eng(x,3)+(u||'');
const sgn=v=>(v>0?'+':v<0?'−':'')+Math.abs(v);

/* ================= RC low-pass / high-pass explorer ================= */
Widgets['l7-rc']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const pm=new W.Plot(left,{w:600,h:250,xlog:true,xmin:1,xmax:1e6,ymin:-60,ymax:6,yticks:[-60,-40,-20,-3,0],ml:54,mb:30,ylabel:'gain (dB)'});
  const pp=new W.Plot(left,{w:600,h:200,xlog:true,xmin:1,xmax:1e6,ymin:-100,ymax:100,yticks:[-90,-45,0,45,90],ml:54,mb:40,xlabel:'frequency (Hz)',ylabel:'phase (°)'});
  W.legend(left,[{color:'var(--v)',text:'exact gain'},{color:'var(--gold)',text:'straight-line (Bode) approximation'},{color:'var(--g)',text:'phase of V_o / V_i'}]);
  const mode=W.seg(ctrl,[{k:'lp',t:'Low-pass'},{k:'hp',t:'High-pass'}],'lp',draw);
  const sR=W.slider(ctrl,{label:'Resistance R',min:100,max:1e6,log:true,value:1e4,fmt:v=>eng(v,'Ω'),onInput:draw});
  const sC=W.slider(ctrl,{label:'Capacitance C',min:1e-9,max:1e-5,log:true,value:16e-9,fmt:v=>eng(v,'F'),onInput:draw});
  const sF=W.slider(ctrl,{label:'Probe frequency f',min:1,max:1e6,log:true,value:500,fmt:v=>eng(v,'Hz'),onInput:draw});
  const ro=W.readouts(right,[{k:'fc',label:'cutoff  f_c = 1/(2πRC)',cls:'cy'},{k:'u',label:'probe in units of f_c',cls:''},{k:'g',label:'gain |V_o/V_i|',cls:'cv'},{k:'db',label:'gain in dB',cls:'cv'},{k:'ph',label:'phase of V_o / V_i',cls:'cg'},{k:'asy',label:'Bode straight-line value',cls:'cy'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const lp=mode.get()==='lp';
    const R=sR.get(),C=sC.get(),f=sF.get(),fc=1/(2*PI*R*C);
    const mag=u=>lp?1/Math.sqrt(1+u*u):u/Math.sqrt(1+u*u);
    const dB=u=>Math.max(-90,20*L10(mag(u)));
    const asy=u=>lp?-20*L10(Math.max(1,u)):20*L10(Math.min(1,u));
    const ph=u=>(lp?0:90)-Math.atan(u)*180/PI;
    const pa=u=>{const t=-45*(L10(u)+1);const v=Math.max(-90,Math.min(0,t));return lp?v:90+v;};
    pm.clear();pp.clear();
    pm.hline(-3,'sm dash');
    pm.fn(x=>asy(x/fc),'sy dash',200);
    pm.fn(x=>dB(x/fc),'sv',300);
    pm.vline(fc,'sy dash');pm.vline(f,'sm dash');
    pm.dot(f,Math.max(-60,dB(f/fc)),'fv',5);
    pp.fn(x=>pa(x/fc),'sy dash',200);
    pp.fn(x=>ph(x/fc),'sg',300);
    pp.vline(fc,'sy dash');pp.vline(f,'sm dash');
    pp.dot(f,ph(f/fc),'fg',5);
    const u=f/fc;
    ro.set('fc',eng(fc,'Hz'));ro.set('u',fmt(u,3)+' × f_c');
    ro.set('g',fmt(mag(u),4));ro.set('db',fmt(20*L10(mag(u)),4)+' dB');
    ro.set('ph',fmt(ph(u),4)+'°');ro.set('asy',fmt(asy(u),4)+' dB  (error '+fmt(20*L10(mag(u))-asy(u),2)+' dB)');
    msg.innerHTML=(lp?'<b>Low-pass.</b> Below f<sub>c</sub> the capacitor is nearly an open circuit and everything gets through. Above it, the gain falls by <b>20 dB for every factor of 10</b> in frequency, and the output lags the input by up to 90°.':'<b>High-pass.</b> Below f<sub>c</sub> the capacitor blocks, so the gain rises at <b>20 dB per decade</b> as frequency goes up. Above f<sub>c</sub> it passes everything, and the output <i>leads</i> the input by up to 90°.')+' At f = f<sub>c</sub> the gain is always 0.707 (−3 dB) and the phase ±45°, whatever R and C you choose; R and C only slide the whole picture left or right.';
  }
  draw();
};

/* ================= series RLC band-pass / band-stop ================= */
Widgets['l7-band']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0.5,xmax:1.5,ymin:0,ymax:1.1,yticks:[0,0.5,0.707,1],ml:54,mb:40,xlabel:'frequency f / f₀',ylabel:'|V_o / V_i|'});
  W.legend(left,[{color:'var(--v)',text:'|V_o / V_i|'},{color:'var(--gold)',text:'half-power level 0.707 and band edges f₁, f₂'}]);
  const mode=W.seg(ctrl,[{k:'bp',t:'Band-pass (V_o across R)'},{k:'bs',t:'Band-stop (V_o across L + C)'}],'bp',draw);
  const sR=W.slider(ctrl,{label:'Resistance R',min:1,max:500,log:true,value:250,fmt:v=>eng(v,'Ω'),onInput:draw});
  const sL=W.slider(ctrl,{label:'Inductance L',min:1e-4,max:1e-2,log:true,value:1e-3,fmt:v=>eng(v,'H'),onInput:draw});
  const sC=W.slider(ctrl,{label:'Capacitance C',min:1e-11,max:1e-9,log:true,value:40e-12,fmt:v=>eng(v,'F'),onInput:draw});
  const ro=W.readouts(right,[{k:'f0',label:'centre frequency f₀ = 1/(2π√LC)',cls:'cy'},{k:'Q',label:'quality factor Q = ω₀L/R',cls:'cv'},{k:'bw',label:'bandwidth  BW = R/(2πL)',cls:'cg'},{k:'f12',label:'band edges f₁ , f₂',cls:''},{k:'sel',label:'what Q is telling you',cls:'ci'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const bp=mode.get()==='bp';
    const R=sR.get(),L=sL.get(),C=sC.get();
    const w0=1/Math.sqrt(L*C),f0=w0/(2*PI),Q=w0*L/R,bw=R/(2*PI*L);
    const k=1/(2*Q),r=Math.sqrt(1+k*k);
    const f1=f0*(r-k),f2=f0*(r+k);
    const H=u=>{const t=Q*(u-1/u);return bp?1/Math.sqrt(1+t*t):Math.abs(t)/Math.sqrt(1+t*t);};
    plot.clear();
    plot.hline(0.7071,'sy dash');
    plot.vline(f1/f0,'sy dash');plot.vline(f2/f0,'sy dash');
    plot.fn(u=>H(u),'sv',700);
    plot.dot(1,bp?1:0,'fy',5);
    ro.set('f0',eng(f0,'Hz'));ro.set('Q',fmt(Q,3));ro.set('bw',eng(bw,'Hz')+'  (= f₀/Q)');
    ro.set('f12',eng(f1,'Hz')+' , '+eng(f2,'Hz'));
    ro.set('sel',Q>10?'narrow and selective (high Q)':Q>2?'moderate Q':'broad, barely selective (low Q)');
    msg.innerHTML=(bp?'<b>Band-pass.</b> At f₀ the L and C reactances cancel, so the loop impedance is just R and the whole source voltage lands on R: gain 1. Away from f₀ the series L and C get in the way and the gain falls on both sides.':'<b>Band-stop.</b> The output is taken across L and C together. At f₀ their reactances cancel and the pair looks like a short circuit, so the output is zero: a <i>notch</i>. Far from f₀ the series LC is large and almost all the voltage appears at the output.')+' Making R smaller raises Q and narrows the band; the horizontal axis here is in units of f₀, so only Q changes the shape.';
  }
  draw();
};

/* ================= Bode plot builder ================= */
Widgets['l7-bode']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const XMIN=0.1,XMAX=1e4;
  const pm=new W.Plot(left,{w:600,h:260,xlog:true,xmin:XMIN,xmax:XMAX,ymin:-100,ymax:80,yticks:[-100,-80,-60,-40,-20,0,20,40,60,80],ml:54,mb:30,ylabel:'magnitude (dB)'});
  const pp=new W.Plot(left,{w:600,h:220,xlog:true,xmin:XMIN,xmax:XMAX,ymin:-270,ymax:270,yticks:[-270,-180,-90,0,90,180,270],ml:54,mb:40,xlabel:'ω  (rad/s)',ylabel:'phase (°)'});
  W.legend(left,[{color:'var(--v)',text:'exact magnitude'},{color:'var(--g)',text:'exact phase'},{color:'var(--gold)',text:'straight-line sketch'},{color:'var(--muted)',text:'probe ω'}]);
  const sK=W.slider(ctrl,{label:'Constant K',min:-40,max:40,step:1,value:0,fmt:v=>v+' dB',onInput:draw});
  const org=W.seg(ctrl,[{k:'0',t:'no jω term'},{k:'1',t:'jω (zero at 0)'},{k:'-1',t:'1/jω (pole at 0)'}],'0',draw);
  const z1=W.seg(ctrl,[{k:'0',t:'zero 1 off'},{k:'1',t:'zero 1 on'}],'1',draw);
  const sz=W.slider(ctrl,{label:'Zero corner ω_z',min:0.3,max:3000,log:true,value:10,fmt:v=>fmt(v,3)+' rad/s',onInput:draw});
  const p1=W.seg(ctrl,[{k:'0',t:'pole 1 off'},{k:'1',t:'pole 1 on'}],'1',draw);
  const sp1=W.slider(ctrl,{label:'Pole 1 corner ω_p1',min:0.3,max:3000,log:true,value:100,fmt:v=>fmt(v,3)+' rad/s',onInput:draw});
  const p2=W.seg(ctrl,[{k:'0',t:'pole 2 off'},{k:'1',t:'pole 2 on'}],'0',draw);
  const sp2=W.slider(ctrl,{label:'Pole 2 corner ω_p2',min:0.3,max:3000,log:true,value:1000,fmt:v=>fmt(v,3)+' rad/s',onInput:draw});
  const sw=W.slider(ctrl,{label:'Probe ω',min:0.1,max:1e4,log:true,value:30,fmt:v=>fmt(v,3)+' rad/s',onInput:draw});
  const ro=W.readouts(right,[{k:'H',label:'transfer function',cls:'cy'},{k:'sl',label:'slope of the sketch (dB/decade), left to right',cls:'cv'},{k:'ex',label:'exact at probe',cls:'cg'},{k:'as',label:'sketch at probe',cls:'cy'},{k:'er',label:'error at probe',cls:''}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const n=parseInt(org.get(),10),K=sK.get();
    const zs=[],ps=[];
    if(z1.get()==='1')zs.push(sz.get());
    if(p1.get()==='1')ps.push(sp1.get());
    if(p2.get()==='1')ps.push(sp2.get());
    const mag=w=>{let m=K+n*20*L10(w);zs.forEach(c=>{m+=10*L10(1+(w/c)*(w/c));});ps.forEach(c=>{m-=10*L10(1+(w/c)*(w/c));});return m;};
    const ph=w=>{let p=n*90;zs.forEach(c=>{p+=Math.atan(w/c)*180/PI;});ps.forEach(c=>{p-=Math.atan(w/c)*180/PI;});return p;};
    const am=w=>{let m=K+n*20*L10(w);zs.forEach(c=>{m+=20*Math.max(0,L10(w/c));});ps.forEach(c=>{m-=20*Math.max(0,L10(w/c));});return m;};
    const ap=w=>{let p=n*90;const r=c=>90*Math.max(0,Math.min(1,(L10(w/c)+1)/2));zs.forEach(c=>{p+=r(c);});ps.forEach(c=>{p-=r(c);});return p;};
    const w=sw.get();
    pm.clear();pp.clear();
    pm.hline(0,'sm dash');
    zs.concat(ps).forEach(c=>{pm.vline(c,'sm dash');pp.vline(c,'sm dash');});
    pm.vline(w,'sm');pp.vline(w,'sm');
    pm.fn(x=>am(x),'sy',400);pm.fn(x=>mag(x),'sv',400);
    pp.fn(x=>ap(x),'sy',400);pp.fn(x=>ph(x),'sg',400);
    // slope string
    const br=zs.map(c=>[c,1]).concat(ps.map(c=>[c,-1])).sort((a,b)=>a[0]-b[0]);
    let s=n*20;const parts=[sgn(s)];
    br.forEach(b=>{s+=20*b[1];parts.push(sgn(s));});
    ro.set('sl',parts.map(t=>t===''?'0':t).join('  →  '));
    let num='',den='';
    if(n===1)num+='jω';
    if(n===-1)den+='jω';
    zs.forEach(c=>{num+='(1+jω/'+fmt(c,3)+')';});
    ps.forEach(c=>{den+='(1+jω/'+fmt(c,3)+')';});
    const kk=Math.pow(10,K/20);
    ro.set('H',fmt(kk,3)+' · '+(num||'1')+(den?' / '+den:''));
    ro.set('ex',fmt(mag(w),4)+' dB  ,  '+fmt(ph(w),4)+'°');
    ro.set('as',fmt(am(w),4)+' dB  ,  '+fmt(ap(w),4)+'°');
    ro.set('er',fmt(mag(w)-am(w),3)+' dB  ,  '+fmt(ph(w)-ap(w),3)+'°');
    msg.innerHTML='<b>How to read it.</b> Each pole bends the magnitude line <b>down</b> by 20 dB/decade at its corner and each zero bends it <b>up</b> by 20; the phase moves 90° over the two decades around the corner (the gold ramp). The exact curves are smoother: the biggest magnitude error is <b>3 dB</b>, right at a corner. Put two corners close together to watch the slopes add.';
  }
  draw();
};
})();
