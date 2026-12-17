/* Lecture 5 widgets: ideal transformer, impedance matching, loaded transformer */
(function(){
'use strict';
const PI=Math.PI, rad=PI/180, C=W.C;
const fmt=(x,d)=>W.trim(x,d||3);
const T=(g,x,y,s,cls,anchor)=>g.appendChild(W.sv('text',{x:x,y:y,class:cls||'s m','text-anchor':anchor||'start',text:s}));
const pol=(m,a)=>new C(m*Math.cos(a*rad),m*Math.sin(a*rad));

/* ================= ideal transformer ================= */
Widgets['l5-ideal']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0,xmax:40,ymin:-500,ymax:500,xticks:[0,10,20,30,40],yn:4,ml:54,mb:40,xlabel:'time (ms)  (50 Hz)',ylabel:'volts'});
  W.legend(left,[{color:'var(--v)',text:'primary voltage v_p'},{color:'var(--i)',text:'secondary voltage v_s'}]);
  const sV=W.slider(ctrl,{label:'Primary voltage V_p (rms)',min:50,max:400,step:10,value:240,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const sNp=W.slider(ctrl,{label:'Primary turns N_p',min:50,max:1000,step:10,value:500,fmt:v=>v.toFixed(0),onInput:draw});
  const sNs=W.slider(ctrl,{label:'Secondary turns N_s',min:50,max:1000,step:10,value:250,fmt:v=>v.toFixed(0),onInput:draw});
  const sR=W.slider(ctrl,{label:'Load resistance R_L',min:2,max:100,step:1,value:20,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const ro=W.readouts(right,[{k:'a',label:'turns ratio  a = N_p / N_s',cls:'cy'},{k:'Vs',label:'secondary voltage V_s',cls:'ci'},{k:'Is',label:'secondary current I_s',cls:'ci'},{k:'Ip',label:'primary current I_p',cls:'cv'},{k:'P',label:'power in = power out',cls:'cp'},{k:'Zin',label:'Z_in seen by the source = a²R_L',cls:'cg'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const V=sV.get(),Np=sNp.get(),Ns=sNs.get(),R=sR.get();
    const a=Np/Ns, Vs=V/a, Is=Vs/R, Ip=Is/a, P=Vs*Is;
    const pk=Math.max(V,Vs)*Math.SQRT2, lim=Math.ceil(pk*1.1/100)*100;
    plot.setRange(0,40,-lim,lim);
    plot.clear();
    plot.fn(t=>V*Math.SQRT2*Math.sin(2*PI*t/20),'sv');
    plot.fn(t=>Vs*Math.SQRT2*Math.sin(2*PI*t/20),'si');
    ro.set('a',fmt(a,4));ro.set('Vs',fmt(Vs,4)+' V');ro.set('Is',fmt(Is,4)+' A');ro.set('Ip',fmt(Ip,4)+' A');
    ro.set('P',fmt(P,4)+' W');ro.set('Zin',fmt(a*a*R,4)+' Ω');
    const kind=Np>Ns?'<b>step-down</b>: fewer secondary turns, so lower voltage but <b>higher current</b>':Np<Ns?'<b>step-up</b>: more secondary turns, so higher voltage but <b>lower current</b>':'<b>1 : 1</b> (isolation transformer): voltage and current unchanged';
    msg.innerHTML='This is a '+kind+'. Voltage × current is the same on both sides ('+fmt(V*Ip,4)+' VA in, '+fmt(Vs*Is,4)+' VA out) because the ideal transformer wastes nothing. Both waveforms rise and fall together because of the dot convention.';
  }
  draw();
};

/* ================= impedance matching with a transformer ================= */
Widgets['l5-match']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:1,xmax:30,ymin:0,ymax:0.6,xticks:[1,5,10,15,20,25,30],yn:4,ml:54,mb:40,xlabel:'turns ratio a = N_p / N_s',ylabel:'load power (W)'});
  W.legend(left,[{color:'var(--p)',text:'power in the load'},{color:'var(--gold)',text:'your turns ratio'}]);
  const sRs=W.slider(ctrl,{label:'Source resistance R_s',min:50,max:2000,step:50,value:800,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sRL=W.slider(ctrl,{label:'Load resistance R_L (speaker)',min:2,max:50,step:1,value:8,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sa=W.slider(ctrl,{label:'Turns ratio a',min:1,max:30,step:0.5,value:1,fmt:v=>v.toFixed(1)+' : 1',onInput:draw});
  W.button(ctrl,'Pick the best turns ratio',()=>{sa.set(Math.min(30,Math.round(Math.sqrt(sRs.get()/sRL.get())*2)/2));draw();});
  const ro=W.readouts(right,[{k:'P',label:'power in the load',cls:'cp'},{k:'Zin',label:'load as seen by the source: a²R_L',cls:'cg'},{k:'abest',label:'ideal a = √(R_s / R_L)',cls:'cy'},{k:'Pm',label:'maximum possible E²/(4R_s)',cls:'cy'},{k:'pc',label:'fraction of maximum',cls:'cg'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const E=40;
  function draw(){
    const Rs=sRs.get(),RL=sRL.get(),a=sa.get();
    const P=x=>E*E*x*x*RL/((Rs+x*x*RL)**2);
    const Pm=E*E/(4*Rs);
    plot.setRange(1,30,0,Math.max(0.1,Math.ceil(Pm*1.2*10)/10));
    plot.clear();
    plot.fn(P,'sp');
    plot.dot(a,P(a),'fy',6);
    ro.set('P',fmt(P(a)*1000,4)+' mW');ro.set('Zin',fmt(a*a*RL,4)+' Ω');ro.set('abest',fmt(Math.sqrt(Rs/RL),3));
    ro.set('Pm',fmt(Pm*1000,4)+' mW');ro.set('pc',fmt(100*P(a)/Pm,3)+' %');
    msg.innerHTML='This is <b>Lecture 4\'s maximum-power theorem</b> with a transformer as the matching tool. The source "wants" to see a load equal to its own resistance R<sub>s</sub>. A transformer makes the small load look like <b>a²R<sub>L</sub></b>, so choosing a = √(R<sub>s</sub>/R<sub>L</sub>) gives the match. With a = 1 the load gets only '+fmt(100*P(1)/Pm,3)+' % of the maximum.';
  }
  draw();
};

/* ================= loaded transformer, regulation and efficiency ================= */
Widgets['l5-load']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,330);
  const sx=W.slider(ctrl,{label:'Load (fraction of rated 25 kVA)',min:0,max:125,step:5,value:100,fmt:v=>v.toFixed(0)+' %',onInput:draw});
  const sp=W.slider(ctrl,{label:'Load angle φ₂ (+ lagging, − leading)',min:-45,max:60,step:1,value:37,fmt:v=>(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(0)+'°  (pf '+Math.cos(v*rad).toFixed(2)+')',onInput:draw});
  const ro=W.readouts(right,[{k:'I',label:'load current I',cls:'ci'},{k:'V1',label:'V₁ needed for 2400 V at the load',cls:'cv'},{k:'reg',label:'voltage regulation',cls:'cy'},{k:'Pc',label:'core loss (fixed)',cls:'cp'},{k:'Pcu',label:'copper loss  I²R_e',cls:'cp'},{k:'Po',label:'output power',cls:'cg'},{k:'eta',label:'efficiency η',cls:'cg'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const Ze=new C(2.7648,6.912), Ib=25000/2400, Pc0=200, Pcu0=300, EX=8;
  function draw(){
    const x=sx.get()/100, ph=sp.get();
    const V2=new C(2400,0), I=pol(x*Ib,-ph), drop=I.mul(Ze), V1=V2.add(drop);
    const reg=(V1.abs()-2400)/2400*100;
    const Pcu=x*x*Pcu0, Po=x*25000*Math.cos(ph*rad), eta=Po>0?100*Po/(Po+Pc0+Pcu):0;
    svg.innerHTML='';
    const ox=36, oy=235, k=400/2400;
    const X=z=>ox+z.re*k, Y=z=>oy-z.im*k;
    const dR=pol(x*Ib*Ze.re,-ph), dX=pol(x*Ib*Ze.abs()*Math.sin(Math.atan2(Ze.im,Ze.re)),-ph+90);
    const tipR=V2.add(dR.scale(EX)), tipX=tipR.add(dX.scale(EX));
    svg.appendChild(W.sv('line',{x1:10,y1:oy,x2:550,y2:oy,class:'ax'}));
    W.arrowPx(svg,X(new C(0,0)),Y(new C(0,0)),X(V2),Y(V2),'sv','fv',10);
    T(svg,X(V2)/2+10,oy+20,'V₂′ = 2400 V (reference)','s b tv','middle');
    const Ipx=I.scale(Math.min(1,12)*9);
    W.arrowPx(svg,ox,oy,ox+Ipx.re,oy-Ipx.im,'si','fi',9);
    T(svg,ox+Ipx.re+6,oy-Ipx.im+(Ipx.im<0?14:-8),'I','s b ti');
    W.arrowPx(svg,X(V2),Y(V2),X(tipR),Y(tipR),'sg','fg',8);
    W.arrowPx(svg,X(tipR),Y(tipR),X(tipX),Y(tipX),'sp','fp',8);
    W.arrowPx(svg,ox,oy,X(tipX),Y(tipX),'sy','fy',10);
    T(svg,X(tipX),Y(tipX)-12,'V₁','s b ty','middle');
    T(svg,X(tipR)+8,Y(tipR)+14,'IR_e','s b tg');
    T(svg,X(tipX)+8,Y(tipX)+4,'IX_e','s b tp');
    T(svg,16,24,'Phasor diagram (drops drawn '+EX+'× larger than true size)','s m');
    ro.set('I',fmt(x*Ib,4)+' A');ro.set('V1',fmt(V1.abs(),5)+' V');ro.set('reg',(reg>=0?'':'−')+fmt(Math.abs(reg),3)+' %');
    ro.set('Pc',Pc0+' W');ro.set('Pcu',fmt(Pcu,4)+' W');ro.set('Po',fmt(Po,5)+' W');ro.set('eta',Po>0?fmt(eta,4)+' %':'—');
    msg.innerHTML=(ph<0?'With a <b>leading</b> (capacitive) load the I X<sub>e</sub> drop points back toward V₂′, so V₁ can be <i>lower</i> than the load voltage: negative regulation.':ph===0?'With a <b>resistive</b> load the I R<sub>e</sub> drop is in phase with V₂′ and I X<sub>e</sub> is nearly at right angles, so the regulation is small.':'With a <b>lagging</b> (inductive) load both drops add up almost in line with V₂′, so the secondary voltage sags most.')+' Core loss stays at '+Pc0+' W at every load, while copper loss grows as the <b>square</b> of the current.';
  }
  draw();
};
})();
