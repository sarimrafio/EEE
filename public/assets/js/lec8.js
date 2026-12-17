/* Lecture 8 widgets: three-phase phasors, Y vs Delta explorer, constant power, two-wattmeter */
(function(){
'use strict';
const PI=Math.PI, D=PI/180, S3=Math.sqrt(3);
const fmt=(x,d)=>W.trim(x,d||3);
const eng=(x,u)=>W.eng(x,3)+(u||'');

/* ================= rotating phasors and waveforms ================= */
Widgets['l8-phasors']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const wave=new W.Plot(left,{w:600,h:230,xmin:0,xmax:720,ymin:-1.4,ymax:1.4,xticks:[0,90,180,270,360,450,540,630,720],yticks:[-1,0,1],ml:54,mb:38,xlabel:'ωt (degrees)',ylabel:'e / E_m'});
  const ph=new W.Plot(left,{w:600,h:300,xmin:-1.5,xmax:1.5,ymin:-1.25,ymax:1.25,xticks:[-1,0,1],yticks:[-1,0,1],ml:150,mr:150,mb:20});
  W.legend(left,[{color:'var(--v)',text:'phase A'},{color:'var(--i)',text:'phase B'},{color:'var(--p)',text:'phase C'},{color:'var(--gold)',text:'e_A + e_B + e_C'}]);
  const seq=W.seg(ctrl,[{k:'abc',t:'Sequence ABC'},{k:'acb',t:'Sequence ACB'}],'abc',draw);
  const sT=W.slider(ctrl,{label:'Angle ωt',min:0,max:720,step:1,value:30,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const ro=W.readouts(right,[{k:'a',label:'e_A / E_m',cls:'cv'},{k:'b',label:'e_B / E_m',cls:'ci'},{k:'c',label:'e_C / E_m',cls:'cp'},{k:'s',label:'sum of the three',cls:'cy'},{k:'ab',label:'line voltage |e_A − e_B| / E_m',cls:'cg'},{k:'sq',label:'√3 × phase peak (for comparison)',cls:'cg'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const abc=seq.get()==='abc',t=sT.get();
    const pb=abc?-120:120, pc=abc?120:-120;
    const e=(th,p)=>Math.sin((th+p)*D);
    wave.clear();
    wave.fn(x=>e(x,0),'sv',300);wave.fn(x=>e(x,pb),'si',300);wave.fn(x=>e(x,pc),'sp',300);
    wave.hline(0,'sy dash');
    wave.vline(t,'sm dash');
    wave.dot(t,e(t,0),'fv',5);wave.dot(t,e(t,pb),'fi',5);wave.dot(t,e(t,pc),'fp',5);
    wave.dot(t,e(t,0)+e(t,pb)+e(t,pc),'fy',5);
    ph.clear();
    const circ=[];for(let k=0;k<=120;k++){const a=k*3*D;circ.push([Math.cos(a),Math.sin(a)]);}
    ph.path(circ,'sm dash');
    [[0,'v','A'],[pb,'i','B'],[pc,'p','C']].forEach(([p,c,n])=>{
      const a=(t+p)*D,x=Math.cos(a),y=Math.sin(a);
      ph.path([[x,y],[0,y]],'sm dash');
      ph.path([[0,0],[x,y]],'s'+c);
      ph.dot(x,y,'f'+c,6);
      ph.text(x*1.14,y*1.14,n,'l b t'+c,'middle');
    });
    ph.text(0,-1.2,'height of each tip = that phase’s voltage','s m','middle');
    const a=e(t,0),b=e(t,pb),c=e(t,pc);
    ro.set('a',fmt(a,3));ro.set('b',fmt(b,3));ro.set('c',fmt(c,3));{const sm=a+b+c;ro.set('s',fmt(Math.abs(sm)<1e-9?0:sm,3));}
    ro.set('ab',fmt(Math.abs(a-b),3));ro.set('sq',fmt(S3,4));
    msg.innerHTML=(abc?'<b>ABC:</b> A crosses the fixed +x direction first, then B (120° later), then C.':'<b>ACB:</b> A is first, then C, then B: the same machine, run the other way round, or two lines swapped.')+' Drag ωt anywhere: the three heights always add to <b>zero</b>, and the biggest line-to-line difference reaches <b>√3 = 1.732</b> times one phase peak.';
  }
  draw();
};

/* ================= Y versus Delta explorer ================= */
Widgets['l8-yd']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xlog:true,xmin:1,xmax:100,ymin:0,ymax:100,ml:62,mb:40,xlabel:'load resistance per phase R (Ω)',ylabel:'total power (kW)'});
  W.legend(left,[{color:'var(--v)',text:'same load in Y'},{color:'var(--p)',text:'same load in Δ (always 3×)'},{color:'var(--gold)',text:'your R'}]);
  const mode=W.seg(ctrl,[{k:'y',t:'Y load'},{k:'d',t:'Δ load'}],'y',draw);
  const sV=W.slider(ctrl,{label:'Line voltage V_L',min:100,max:1000,step:10,value:400,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const sR=W.slider(ctrl,{label:'Resistance per phase R',min:1,max:100,step:0.5,value:10,fmt:v=>fmt(v,3)+' Ω',onInput:draw});
  const sX=W.slider(ctrl,{label:'Reactance per phase X (+ inductive)',min:-50,max:50,step:0.5,value:0,fmt:v=>(v>=0?'+':'−')+fmt(Math.abs(v),3)+' Ω',onInput:draw});
  const ro=W.readouts(right,[{k:'vp',label:'phase voltage V_φ',cls:'cv'},{k:'ip',label:'phase current I_φ',cls:'ci'},{k:'il',label:'line current I_L',cls:'ci'},{k:'pf',label:'power factor',cls:'cy'},{k:'p',label:'real power P = √3 V_L I_L cos φ',cls:'cp'},{k:'q',label:'reactive power Q',cls:'cg'},{k:'s',label:'apparent power S',cls:'cg'},{k:'o',label:'same load in the other connection',cls:'cy'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const Y=mode.get()==='y',V=sV.get(),R=sR.get(),X=sX.get();
    const Z=Math.hypot(R,X);
    const Vp=Y?V/S3:V, Ip=Vp/Z, Il=Y?Ip:S3*Ip;
    const pf=R/Z, P=S3*V*Il*pf, S=S3*V*Il, Q=Math.sqrt(Math.max(0,S*S-P*P))*(X>=0?1:-1);
    const Po=Y?3*P:P/3;
    ro.set('vp',fmt(Vp,4)+' V'+(Y?'  (= V_L/√3)':'  (= V_L)'));
    ro.set('ip',fmt(Ip,4)+' A');ro.set('il',fmt(Il,4)+' A'+(Y?'  (= I_φ)':'  (= √3 I_φ)'));
    ro.set('pf',fmt(pf,3)+(X>0?' lagging':X<0?' leading':''));
    ro.set('p',fmt(P/1000,4)+' kW');ro.set('q',fmt(Q/1000,4)+' kvar');ro.set('s',fmt(S/1000,4)+' kVA');
    ro.set('o',fmt(Po/1000,4)+' kW  ('+(Y?'×3 if you reconnect it as Δ':'÷3 if you reconnect it as Y')+')');
    const pY=r=>V*V*r/(r*r+X*X)/1000, pD=r=>3*V*V*r/(r*r+X*X)/1000;
    let ymax=0;for(let k=0;k<=60;k++){const r=Math.pow(100,k/60);ymax=Math.max(ymax,pD(r));}
    plot.setRange(1,100,0,ymax*1.08);
    plot.clear();
    plot.fn(pY,'sv',160);plot.fn(pD,'sp',160);
    plot.vline(R,'sy dash');
    plot.dot(R,Y?pY(R):pD(R),Y?'fv':'fp',6);
    msg.innerHTML='Reconnecting <b>the same three impedances</b> from Y to Δ puts the <b>full line voltage</b> across each one instead of V<sub>L</sub>/√3, so the phase current is √3 times bigger, the line current is <b>3 times bigger</b>, and the power is <b>3 times bigger</b>. That is why a motor changes from a gentle start in Y to full power in Δ.';
  }
  draw();
};

/* ================= constant power ================= */
Widgets['l8-power']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0,xmax:360,ymin:-2.2,ymax:3.6,xticks:[0,60,120,180,240,300,360],yticks:[-2,-1,0,1,2,3],ml:54,mb:40,xlabel:'ωt (degrees)',ylabel:'power / (V_φ I_φ)'});
  W.legend(left,[{color:'var(--p)',text:'phase A power (pulsates)'},{color:'var(--i)',text:'phases B, C'},{color:'var(--gold)',text:'three-phase total'}]);
  const sP=W.slider(ctrl,{label:'Load angle φ  (+ lagging, − leading)',min:-90,max:90,step:1,value:37,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const ro=W.readouts(right,[{k:'pf',label:'power factor cos φ',cls:'cy'},{k:'one',label:'average power of one phase',cls:'cp'},{k:'rip',label:'swing of one phase (peak to peak)',cls:'cp'},{k:'tot',label:'total three-phase power 3 cos φ',cls:'cy'},{k:'trip',label:'swing of the total',cls:'cg'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const f=sP.get()*D,c=Math.cos(f);
    const p=(x,sh)=>c-Math.cos(2*(x-sh)*D-f);
    plot.clear();
    plot.fn(x=>p(x,120),'si',300);plot.fn(x=>p(x,240),'si',300);plot.fn(x=>p(x,0),'sp',300);
    plot.hline(3*c,'sy');
    plot.hline(0,'sm dash');
    plot.text(5,3*c+0.22,'total = '+fmt(3*c,3),'s b ty');
    ro.set('pf',fmt(c,3));ro.set('one',fmt(c,3)+' V_φ I_φ');ro.set('rip',fmt(2,1)+' V_φ I_φ (twice the line frequency)');
    ro.set('tot',fmt(3*c,3)+' V_φ I_φ');ro.set('trip',fmt(0,1)+'  (perfectly steady)');
    msg.innerHTML='Each phase alone delivers a power that <b>pulsates at twice the line frequency</b>'+(Math.abs(c)<1?' and even runs backwards (energy returned) for part of each cycle':'')+'. But the three ripples are 120° apart in their own cycle, so they cancel exactly. Whatever the power factor, the total is the flat gold line <b>3 V<sub>φ</sub>I<sub>φ</sub> cos φ</b>: that is why three-phase machines run smoothly.';
  }
  draw();
};

/* ================= two-wattmeter method ================= */
Widgets['l8-twowatt']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:-90,xmax:90,ymin:-1.1,ymax:1.1,xticks:[-90,-60,-30,0,30,60,90],yticks:[-1,-0.5,0,0.5,1],ml:54,mb:40,xlabel:'load angle φ (degrees, + lagging)',ylabel:'reading / (V_L I_L)'});
  W.legend(left,[{color:'var(--v)',text:'W₁ = V_L I_L cos(30° − φ)'},{color:'var(--i)',text:'W₂ = V_L I_L cos(30° + φ)'},{color:'var(--gold)',text:'W₁ + W₂'}]);
  const sP=W.slider(ctrl,{label:'Load angle φ',min:-90,max:90,step:1,value:37,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const sV=W.slider(ctrl,{label:'Line voltage V_L',min:100,max:700,step:10,value:400,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const sI=W.slider(ctrl,{label:'Line current I_L',min:1,max:50,step:1,value:10,fmt:v=>v.toFixed(0)+' A',onInput:draw});
  const ro=W.readouts(right,[{k:'pf',label:'power factor cos φ',cls:'cy'},{k:'w1',label:'W₁ reading',cls:'cv'},{k:'w2',label:'W₂ reading',cls:'ci'},{k:'sum',label:'W₁ + W₂ = total power',cls:'cp'},{k:'chk',label:'√3 V_L I_L cos φ (check)',cls:'cg'},{k:'phi',label:'φ recovered from tan φ = √3 (W₁ − W₂)/(W₁ + W₂)',cls:'cy'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const phi=sP.get(),V=sV.get(),I=sI.get(),VI=V*I;
    const w1=VI*Math.cos((30-phi)*D),w2=VI*Math.cos((30+phi)*D);
    plot.clear();
    plot.fn(x=>Math.cos((30-x)*D),'sv',200);plot.fn(x=>Math.cos((30+x)*D),'si',200);
    plot.fn(x=>Math.cos((30-x)*D)+Math.cos((30+x)*D),'sy',200);
    plot.hline(0,'sm dash');plot.vline(phi,'sm dash');
    plot.dot(phi,Math.cos((30-phi)*D),'fv',5);plot.dot(phi,Math.cos((30+phi)*D),'fi',5);
    const sum=w1+w2;
    ro.set('pf',fmt(Math.cos(phi*D),3));ro.set('w1',fmt(w1,5)+' W');ro.set('w2',fmt(w2,5)+' W');
    ro.set('sum',fmt(sum,5)+' W');ro.set('chk',fmt(S3*VI*Math.cos(phi*D),5)+' W');
    const rec=Math.abs(sum)<1e-9?(w1>w2?90:-90):Math.atan(S3*(w1-w2)/sum)/D;
    ro.set('phi',fmt(rec,4)+'°');
    const a=Math.abs(phi);
    msg.innerHTML=a<60?'Both meters read forwards, and each one on its own means nothing: only the <b>sum</b> is the power.':a===60?'At cos φ = 0.5 one meter reads exactly <b>zero</b>.':'<b>Beyond φ = 60° (pf below 0.5) one meter reads backwards</b>: swap its leads and subtract its reading from the other.';
  }
  draw();
};
})();
