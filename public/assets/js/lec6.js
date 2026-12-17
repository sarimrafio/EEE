/* Lecture 6 widgets: RC transients, series RLC damping, resonance */
(function(){
'use strict';
const PI=Math.PI;
const fmt=(x,d)=>W.trim(x,d||3);
const eng=(x,u)=>W.eng(x,3)+(u||'');

/* ================= RC charge / discharge ================= */
Widgets['l6-rc']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0,xmax:6,ymin:-1.05,ymax:1.1,xticks:[0,1,2,3,4,5,6],yticks:[-1,-0.5,0,0.5,1],ml:54,mb:40,xlabel:'time in units of τ  (t / τ)',ylabel:'fraction of V'});
  W.legend(left,[{color:'var(--v)',text:'capacitor voltage v_C'},{color:'var(--i)',text:'resistor voltage v_R = i·R  (shows the current)'},{color:'var(--gold)',text:'time probe'}]);
  const mode=W.seg(ctrl,[{k:'ch',t:'Charge'},{k:'dis',t:'Discharge'}],'ch',draw);
  const sR=W.slider(ctrl,{label:'Resistance R',min:1,max:100,step:1,value:10,fmt:v=>v.toFixed(0)+' kΩ',onInput:draw});
  const sC=W.slider(ctrl,{label:'Capacitance C',min:1,max:100,step:1,value:47,fmt:v=>v.toFixed(0)+' µF',onInput:draw});
  const sV=W.slider(ctrl,{label:'Source / initial voltage V',min:1,max:20,step:1,value:12,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const sT=W.slider(ctrl,{label:'Probe time',min:0,max:6,step:0.1,value:1,fmt:v=>v.toFixed(1)+' τ',onInput:draw});
  const ro=W.readouts(right,[{k:'tau',label:'time constant τ = RC',cls:'cy'},{k:'t',label:'probe time',cls:''},{k:'vc',label:'capacitor voltage',cls:'cv'},{k:'i',label:'current',cls:'ci'},{k:'pc',label:'how far to the final value',cls:'cg'},{k:'t5',label:'settled (5τ) after',cls:'cy'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const ch=mode.get()==='ch';
    const R=sR.get()*1e3,C=sC.get()*1e-6,V=sV.get(),x=sT.get(),tau=R*C;
    plot.clear();
    plot.fn(t=>ch?1-Math.exp(-t):Math.exp(-t),'sv');
    plot.fn(t=>ch?Math.exp(-t):-Math.exp(-t),'si');
    plot.vline(x,'sy dash');
    const vc=ch?V*(1-Math.exp(-x)):V*Math.exp(-x), i=(ch?1:-1)*V/R*Math.exp(-x);
    plot.dot(x,vc/V,'fv',5);plot.dot(x,i*R/V,'fi',5);
    ro.set('tau',eng(tau,'s'));ro.set('t',eng(x*tau,'s'));ro.set('vc',fmt(vc,4)+' V');ro.set('i',eng(i,'A'));
    ro.set('pc',fmt(100*(ch?1-Math.exp(-x):1-Math.exp(-x)),4)+' % of the change done');ro.set('t5',eng(5*tau,'s'));
    msg.innerHTML=(ch?'<b>Charging.</b> The capacitor starts as a short circuit, so the first current is the largest, V/R. As it fills up its voltage opposes the source and the current dies away.':'<b>Discharging.</b> The capacitor drives current backwards through R (negative on the plot), starting at V/R and shrinking as the stored charge drains away.')+' Whatever R and C you choose, after <b>1τ</b> it has covered 63.2 % of the way and after <b>5τ</b> it is finished for practical purposes.';
  }
  draw();
};

/* ================= series RLC damping ================= */
Widgets['l6-rlc']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0,xmax:10,ymin:-100,ymax:110,yticks:[-100,-50,0,50,100],ml:54,mb:40,xlabel:'time (ms)',ylabel:'capacitor voltage (V)'});
  W.legend(left,[{color:'var(--v)',text:'v_C(t) after the switch closes'},{color:'var(--muted)',text:'envelope e^(−αt)  (underdamped only)'}]);
  const sR=W.slider(ctrl,{label:'Resistance R',min:2,max:500,step:2,value:40,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sL=W.slider(ctrl,{label:'Inductance L',min:10,max:500,step:10,value:100,fmt:v=>v.toFixed(0)+' mH',onInput:draw});
  const sC=W.slider(ctrl,{label:'Capacitance C',min:1,max:50,step:1,value:10,fmt:v=>v.toFixed(0)+' µF',onInput:draw});
  W.button(ctrl,'Set R for critical damping',()=>{const L=sL.get()*1e-3,C=sC.get()*1e-6;sR.set(Math.min(500,Math.round(2*Math.sqrt(L/C)/2)*2));draw();});
  const ro=W.readouts(right,[{k:'case',label:'response type',cls:'cy'},{k:'a',label:'α = R / 2L',cls:'cv'},{k:'w0',label:'ω₀ = 1/√(LC)',cls:'ci'},{k:'z',label:'damping ratio ζ = α/ω₀',cls:'cg'},{k:'roots',label:'roots s of the characteristic equation',cls:''},{k:'Rc',label:'critical resistance 2√(L/C)',cls:'cy'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const V0=100;
  function draw(){
    const R=sR.get(),L=sL.get()*1e-3,C=sC.get()*1e-6;
    const a=R/(2*L), w0=1/Math.sqrt(L*C), z=a/w0, Rc=2*Math.sqrt(L/C);
    let f,T,kind,roots;
    if(z>1.0005){
      const d=Math.sqrt(a*a-w0*w0),s1=-a+d,s2=-a-d;
      f=t=>(-s2*Math.exp(s1*t)+s1*Math.exp(s2*t))/(s1-s2)*V0;
      T=5/Math.abs(s1);kind='Overdamped';roots='−'+fmt(-s1,4)+' and −'+fmt(-s2,4)+' s⁻¹';
    }else if(z>=0.9995){
      f=t=>V0*Math.exp(-a*t)*(1+a*t);T=6/a;kind='Critically damped';roots='−'+fmt(a,4)+' (double)';
    }else{
      const wd=Math.sqrt(w0*w0-a*a);
      f=t=>V0*Math.exp(-a*t)*(Math.cos(wd*t)+a/wd*Math.sin(wd*t));T=Math.min(6/a,40*2*PI/wd);kind='Underdamped';roots='−'+fmt(a,4)+' ± j'+fmt(wd,4)+' s⁻¹';
      ro.set('case',kind+'  (ringing at ω_d = '+fmt(wd,4)+' rad/s)');
    }
    if(z>=0.9995)ro.set('case',kind);
    plot.o.xticks=undefined;
    plot.setRange(0,T*1000,-100,110);
    plot.clear();
    if(z<0.9995){plot.fn(t=>V0*Math.exp(-a*t/1000),'sm dash');plot.fn(t=>-V0*Math.exp(-a*t/1000),'sm dash');}
    plot.fn(tm=>f(tm/1000),'sv',400);
    if(z>1.0005)ro.set('case',kind);
    ro.set('a',fmt(a,4)+' s⁻¹');ro.set('w0',fmt(w0,4)+' rad/s');ro.set('z',fmt(z,3));ro.set('roots',roots);ro.set('Rc',fmt(Rc,4)+' Ω');
    msg.innerHTML=z>1.0005?'<b>R is bigger than the critical value.</b> The resistor is so dominant that the charge simply oozes out. There is no oscillation, but it is slower than necessary.':z>=0.9995?'<b>Critical damping.</b> This is the smallest R that stops all oscillation, so it returns to zero in the shortest possible time without overshooting. Door closers and meter movements are designed for this.':'<b>Underdamped.</b> The energy sloshes back and forth between C and L, and each swing loses a bit to R. The smaller the R, the longer the ringing. Set R = 0 in your head and it would ring forever at ω₀.';
  }
  draw();
};

/* ================= resonance ================= */
Widgets['l6-res']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0,xmax:300,ymin:0,ymax:1,ml:58,mb:40,xlabel:'frequency f (Hz)',ylabel:'response'});
  W.legend(left,[{color:'var(--v)',text:'response'},{color:'var(--gold)',text:'half-power points'}]);
  const mode=W.seg(ctrl,[{k:'s',t:'Series RLC (10 V source)'},{k:'p',t:'Parallel RLC (10 mA source)'}],'s',draw);
  const sR=W.slider(ctrl,{label:'Resistance setting R',min:1,max:100,step:1,value:10,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sL=W.slider(ctrl,{label:'Inductance L',min:10,max:300,step:5,value:100,fmt:v=>v.toFixed(0)+' mH',onInput:draw});
  const sC=W.slider(ctrl,{label:'Capacitance C',min:2,max:100,step:1,value:10,fmt:v=>v.toFixed(0)+' µF',onInput:draw});
  const ro=W.readouts(right,[{k:'f0',label:'resonant frequency f₀ = 1/(2π√LC)',cls:'cy'},{k:'Q',label:'quality factor Q',cls:'cv'},{k:'bw',label:'bandwidth  f₂ − f₁ = f₀/Q',cls:'cg'},{k:'f12',label:'half-power points f₁ , f₂',cls:''},{k:'pk',label:'peak response',cls:'cp'},{k:'mag',label:'magnification at resonance',cls:'ci'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const ser=mode.get()==='s';
    const L=sL.get()*1e-3,C=sC.get()*1e-6,Rs=sR.get();
    const R=ser?Rs:Rs*100;           // parallel: R_par = 100 × slider so that Q matches the series case
    const w0=1/Math.sqrt(L*C), f0=w0/(2*PI);
    const Q=ser?w0*L/R:R/(w0*L);
    const bw=f0/Q;
    const x=Q, w1=w0*(Math.sqrt(1+1/(4*x*x))-1/(2*x)), w2=w0*(Math.sqrt(1+1/(4*x*x))+1/(2*x));
    const A=ser?10/R:0.01*R;        // peak: current (A) or voltage (V)
    const resp=f=>{const u=f/f0;return A/Math.sqrt(1+Q*Q*(u-1/u)*(u-1/u));};
    plot.setRange(0.3*f0,1.7*f0,0,A*1.12);
    plot.clear();
    plot.hline(A/Math.SQRT2,'sy dash');
    plot.vline(w1/(2*PI),'sy dash');plot.vline(w2/(2*PI),'sy dash');
    plot.fn(f=>resp(f),'sv',400);
    plot.dot(f0,A,'fy',6);
    ro.set('f0',fmt(f0,4)+' Hz');ro.set('Q',fmt(Q,3));ro.set('bw',fmt(bw,3)+' Hz');ro.set('f12',fmt(w1/(2*PI),4)+' , '+fmt(w2/(2*PI),4)+' Hz');
    if(ser){ro.set('pk',fmt(A,3)+' A  (|I|=V/R)');ro.set('mag','V_C = V_L = Q·V = '+fmt(Q*10,4)+' V');}
    else{ro.set('pk',fmt(A,3)+' V  (|Z|=R='+fmt(R,4)+' Ω)');ro.set('mag','I_L = I_C = Q·I = '+fmt(Q*10,4)+' mA');}
    msg.innerHTML=(ser?'<b>Series resonance.</b> At f₀ the reactances cancel, the impedance falls to just R, and the current peaks. Inside, the inductor and capacitor voltages are each <b>Q times</b> the supply.':'<b>Parallel resonance.</b> At f₀ the inductor and capacitor currents cancel, the impedance <i>rises</i> to R, and the voltage peaks. The branch currents circulating inside are each <b>Q times</b> the supply current. (R here is 100 × the slider so that Q matches the series case.)')+' Make R smaller (series) or larger (parallel) to raise Q and sharpen the peak.';
  }
  draw();
};
})();
