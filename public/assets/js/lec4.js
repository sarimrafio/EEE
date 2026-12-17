/* Lecture 4 widgets: superposition, Thevenin/Norton, maximum power transfer */
(function(){
'use strict';
const PI=Math.PI, rad=PI/180, C=W.C;
const fmt=(x,d)=>W.trim(x,d||3);
const T=(g,x,y,s,cls,anchor)=>g.appendChild(W.sv('text',{x:x,y:y,class:cls||'s m','text-anchor':anchor||'start',text:s}));
const pol=(m,a)=>new C(m*Math.cos(a*rad),m*Math.sin(a*rad));
const par=(a,b)=>a.mul(b).div(a.add(b));

function frame(svg,x,y,w,h,title,pts){
  svg.appendChild(W.sv('rect',{x:x,y:y,width:w,height:h,class:'fn gr',rx:6}));
  T(svg,x+10,y+18,title,'s b','start');
  let minx=0,maxx=0,miny=0,maxy=0;pts.forEach(p=>{minx=Math.min(minx,p.re);maxx=Math.max(maxx,p.re);miny=Math.min(miny,p.im);maxy=Math.max(maxy,p.im);});
  const pad=34, sc=Math.min((w-2*pad)/Math.max(maxx-minx,1e-9),(h-2*pad-10)/Math.max(maxy-miny,1e-9));
  const ox=x+pad-minx*sc+((w-2*pad)-(maxx-minx)*sc)/2, oy=y+h-pad+miny*sc-((h-2*pad-10)-(maxy-miny)*sc)/2;
  svg.appendChild(W.sv('line',{x1:x+8,y1:oy,x2:x+w-8,y2:oy,class:'ax'}));
  svg.appendChild(W.sv('line',{x1:ox,y1:y+26,x2:ox,y2:y+h-6,class:'ax'}));
  return {X:z=>ox+z.re*sc, Y:z=>oy-z.im*sc};
}
function vec(svg,m,a,b,cls,fcls,tcls,label,dash,side){
  const x1=m.X(a),y1=m.Y(a),x2=m.X(b),y2=m.Y(b);
  W.arrowPx(svg,x1,y1,x2,y2,cls+(dash?' dash':''),fcls,9);
  const L=Math.hypot(x2-x1,y2-y1)||1, sd=(side||1)*14;
  T(svg,(x1+x2)/2-(y2-y1)/L*sd,(y1+y2)/2+(x2-x1)/L*sd+4,label,'s b '+tcls,'middle');
}

/* ================= superposition ================= */
Widgets['l4-super']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,360);
  const s1=W.slider(ctrl,{label:'E₁ magnitude',min:0,max:60,step:1,value:40,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const s1a=W.slider(ctrl,{label:'E₁ angle',min:-180,max:180,step:5,value:0,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const s2=W.slider(ctrl,{label:'E₂ magnitude',min:0,max:60,step:1,value:30,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const s2a=W.slider(ctrl,{label:'E₂ angle',min:-180,max:180,step:5,value:-60,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const ro=W.readouts(right,[{k:'a',label:'I₃′ (E₁ alone)',cls:'ci'},{k:'b',label:'I₃″ (E₂ alone)',cls:'cg'},{k:'s',label:'I₃′ + I₃″',cls:'cy'},{k:'f',label:'I₃ from solving the full circuit',cls:'cy'},{k:'P',label:'true power in Z₃',cls:'cp'},{k:'Ps',label:'P′ + P″ (the wrong shortcut)',cls:'cr'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const Z1=new C(5,0), Z2=new C(0,10), Z3=new C(8,-6);
  function draw(){
    const E1=pol(s1.get(),s1a.get()), E2=pol(s2.get(),s2a.get());
    const Za=par(Z2,Z3), Zb=par(Z1,Z3);
    const Ia=E1.div(Z1.add(Za)).mul(Za).div(Z3);
    const Ib=E2.div(Z2.add(Zb)).mul(Zb).div(Z3);
    const Y=Z1.inv().add(Z2.inv()).add(Z3.inv());
    const Vx=E1.div(Z1).add(E2.div(Z2)).div(Y), If=Vx.div(Z3);
    const tot=Ia.add(Ib);
    const P=If.abs()*If.abs()*Z3.re, Ps=Ia.abs()**2*Z3.re+Ib.abs()**2*Z3.re;
    svg.innerHTML='';
    const O=new C(0,0);
    const m=frame(svg,10,10,540,340,'Current in Z₃ (amperes): tip-to-tail',[O,Ia,tot,Ib]);
    vec(svg,m,O,Ia,'si','fi','ti','I₃′',false,0);
    vec(svg,m,Ia,tot,'sg','fg','tg','I₃″',true,0);
    vec(svg,m,O,tot,'sy','fy','ty','I₃',false,-1);
    ro.set('a',Ia.polarStr(3)+' A');ro.set('b',Ib.polarStr(3)+' A');ro.set('s',tot.polarStr(3)+' A');ro.set('f',If.polarStr(3)+' A');
    ro.set('P',fmt(P,4)+' W');ro.set('Ps',fmt(Ps,4)+' W');
    msg.innerHTML='Add the <b>phasors</b> (arrows placed tip-to-tail) and you land exactly on the full-circuit answer. But <b>power</b> is not linear: P = |I|²R. The sum of the two powers ('+fmt(Ps,3)+' W) is not the true power ('+fmt(P,3)+' W) unless the two currents happen to be 90° apart. Set E₂ to 0 and the two power numbers agree.';
  }
  draw();
};

/* ================= Thevenin / Norton ================= */
Widgets['l4-thev']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,350);
  const sE=W.slider(ctrl,{label:'Source E (angle 0°)',min:10,max:50,step:1,value:24,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const sR=W.slider(ctrl,{label:'R (series)',min:2,max:15,step:1,value:6,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sC=W.slider(ctrl,{label:'X_C (shunt capacitor)',min:5,max:30,step:1,value:12,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sL=W.slider(ctrl,{label:'X_L (series inductor)',min:0,max:15,step:1,value:4,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sRL=W.slider(ctrl,{label:'Load: resistance',min:1,max:20,step:1,value:6,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sXL=W.slider(ctrl,{label:'Load: reactance',min:-15,max:15,step:1,value:0,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  const ro=W.readouts(right,[{k:'Zth',label:'Z_Th (sources off)',cls:'cy'},{k:'Vth',label:'V_Th (open circuit)',cls:'cv'},{k:'In',label:'I_N = V_Th / Z_Th (short circuit)',cls:'ci'},{k:'Id',label:'Load current: original circuit',cls:'ci'},{k:'It',label:'Load current: Thévenin model',cls:'ci'},{k:'Vl',label:'Load voltage',cls:'cg'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const E=new C(sE.get(),0), R=new C(sR.get(),0), Xc=new C(0,-sC.get()), Xl=new C(0,sL.get()), ZL=new C(sRL.get(),sXL.get());
    const Zth=par(R,Xc).add(Xl), Vth=E.mul(Xc).div(R.add(Xc));
    const In=Vth.div(Zth);
    // original circuit with the load attached: node after R, shunt Xc, series (Xl+ZL)
    const br=Xl.add(ZL);
    const Vn=E.div(R).div(R.inv().add(Xc.inv()).add(br.inv()));
    const Id=Vn.div(br), It=Vth.div(Zth.add(ZL)), Vl=It.mul(ZL);
    svg.innerHTML='';
    const O=new C(0,0);
    const mV=frame(svg,10,10,265,330,'Voltages',[O,Vth,Vl,Vth.sub(Vl)]);
    vec(svg,mV,O,Vth,'sv','fv','tv','V_Th',false,0);
    vec(svg,mV,O,Vl,'sg','fg','tg','V_load',false,0);
    vec(svg,mV,Vl,Vth,'sy','fy','ty','I·Z_Th',true,1);
    const mI=frame(svg,285,10,265,330,'Currents',[O,In,It]);
    vec(svg,mI,O,In,'si','fi','ti','I_N',false,0);
    vec(svg,mI,O,It,'sp','fp','tp','I_load',false,0);
    ro.set('Zth',Zth.rect(3)+' Ω');ro.set('Vth',Vth.polarStr(3)+' V');ro.set('In',In.polarStr(3)+' A');
    ro.set('Id',Id.polarStr(4)+' A');ro.set('It',It.polarStr(4)+' A');ro.set('Vl',Vl.polarStr(3)+' V');
    msg.innerHTML='However you change the network, the <b>direct solution</b> and the <b>Thévenin model</b> give the same load current. The load never learns that the network inside was replaced by one source and one impedance. Notice that the Norton current is simply what the network would push into a short circuit across a–b.';
  }
  draw();
};

/* ================= maximum power transfer ================= */
Widgets['l4-mpt']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const plot=new W.Plot(left,{w:600,h:300,xmin:0,xmax:40,ymin:0,ymax:30,xticks:[0,10,20,30,40],yn:5,ml:46,mb:40,xlabel:'load resistance R_L (Ω)',ylabel:'load power (W)'});
  W.legend(left,[{color:'var(--g)',text:'reactance cancelled (X_L = −X_Th)'},{color:'var(--r)',text:'your current X_L'},{color:'var(--gold)',text:'your operating point'}]);
  const sR=W.slider(ctrl,{label:'Source R_Th',min:1,max:20,step:0.5,value:5,fmt:v=>v.toFixed(1)+' Ω',onInput:draw});
  const sX=W.slider(ctrl,{label:'Source X_Th',min:-10,max:10,step:1,value:4,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  const sRL=W.slider(ctrl,{label:'Load R_L',min:0.5,max:40,step:0.5,value:12,fmt:v=>v.toFixed(1)+' Ω',onInput:draw});
  const sXL=W.slider(ctrl,{label:'Load X_L',min:-15,max:15,step:1,value:0,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  W.button(ctrl,'Match the load (Z_L = Z_Th*)',()=>{sRL.set(sR.get());sXL.set(-sX.get());draw();});
  const ro=W.readouts(right,[{k:'P',label:'power in load',cls:'cp'},{k:'Pm',label:'maximum possible  |V|²/(4R_Th)',cls:'cy'},{k:'pc',label:'fraction of maximum',cls:'cg'},{k:'eta',label:'efficiency  R_L/(R_Th+R_L)',cls:''},{k:'ZL',label:'Z_Th* needed',cls:'cy'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const V=20;
  function draw(){
    const Rt=sR.get(),Xt=sX.get(),R=sRL.get(),X=sXL.get();
    const P=(r,x)=>V*V*r/(((Rt+r)**2)+((Xt+x)**2));
    const Pm=V*V/(4*Rt);
    plot.setRange(0,40,0,Math.max(10,Math.ceil(Pm*1.15/5)*5));
    plot.clear();
    plot.fn(r=>P(r,-Xt),'sg');
    plot.fn(r=>P(r,X),'sr');
    plot.dot(R,P(R,X),'fy',6);
    ro.set('P',fmt(P(R,X),4)+' W');ro.set('Pm',fmt(Pm,4)+' W');ro.set('pc',fmt(100*P(R,X)/Pm,3)+' %');
    ro.set('eta',fmt(100*R/(Rt+R),3)+' %');ro.set('ZL',fmt(Rt,3)+(Xt>=0?' − j':' + j')+fmt(Math.abs(Xt),3)+' Ω');
    const matched=Math.abs(R-Rt)<1e-9&&Math.abs(X+Xt)<1e-9;
    msg.innerHTML=matched?'<b>Matched.</b> The reactances cancel so the circuit is purely resistive, and the load takes the maximum power. Notice the efficiency is only <b>50%</b>: the source impedance wastes exactly as much as the load receives. That is fine for a weak signal source, but a power station would never be run this way.':
      'The green curve peaks at R<sub>L</sub> = R<sub>Th</sub> with the reactance cancelled. Moving X<sub>L</sub> away from −X<sub>Th</sub> (red) lowers the whole curve and shifts its best R<sub>L</sub> to <b>√(R<sub>Th</sub>² + (X<sub>Th</sub>+X<sub>L</sub>)²)</b>.';
  }
  draw();
};
})();
