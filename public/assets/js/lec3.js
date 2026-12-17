/* Lecture 3 widgets: source conversion, two-mesh solver, delta-wye */
(function(){
'use strict';
const PI=Math.PI, rad=PI/180, deg=180/PI, C=W.C;
const fmt=(x,d)=>W.trim(x,d||3);
const T=(g,x,y,s,cls,anchor)=>g.appendChild(W.sv('text',{x:x,y:y,class:cls||'s m','text-anchor':anchor||'start',text:s}));
const pol=(m,a)=>new C(m*Math.cos(a*rad),m*Math.sin(a*rad));

/* phasor panel: items [{z,cls,fcls,tcls,label,dash}], drawn in a box (x,y,w,h) */
function phasorBox(svg,x,y,w,h,title,items){
  svg.appendChild(W.sv('rect',{x:x,y:y,width:w,height:h,class:'fn gr',rx:6}));
  T(svg,x+10,y+18,title,'s b','start');
  const cx=x+w/2, cy=y+h/2+8;
  let m=1e-9; items.forEach(it=>{m=Math.max(m,Math.abs(it.z.re),Math.abs(it.z.im));});
  const sc=Math.min((w/2-22)/m,(h/2-26)/m);
  svg.appendChild(W.sv('line',{x1:x+8,y1:cy,x2:x+w-8,y2:cy,class:'ax'}));
  svg.appendChild(W.sv('line',{x1:cx,y1:y+26,x2:cx,y2:y+h-6,class:'ax'}));
  items.forEach(it=>{
    const X=cx+it.z.re*sc, Y=cy-it.z.im*sc;
    W.arrowPx(svg,cx,cy,X,Y,it.cls+(it.dash?' dash':''),it.fcls,9);
    const far=(X-cx)>w/2-70;
    const ox=far?-6:(X>=cx?6:-6), oy=it.dash?(Y<=cy?16:-8):(Y<=cy?-6:14);
    T(svg,X+ox,Y+oy,it.label,'s b '+it.tcls,(far||X<cx)?'end':'start');
  });
}

/* ================= source conversion ================= */
Widgets['l3-conv']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,330);
  const sE=W.slider(ctrl,{label:'Source E (magnitude)',min:10,max:100,step:1,value:60,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const sA=W.slider(ctrl,{label:'Source E (angle)',min:-90,max:90,step:1,value:30,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const sR=W.slider(ctrl,{label:'Z: resistance R',min:1,max:20,step:1,value:4,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sX=W.slider(ctrl,{label:'Z: reactance X',min:-20,max:20,step:1,value:3,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  const sRL=W.slider(ctrl,{label:'Load: resistance',min:1,max:30,step:1,value:6,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sXL=W.slider(ctrl,{label:'Load: reactance',min:-20,max:20,step:1,value:-2,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  const ro=W.readouts(right,[{k:'I',label:'Equivalent current source  I = E/Z',cls:'ci'},{k:'Iv',label:'Load current, voltage-source model',cls:'ci'},{k:'Ii',label:'Load current, current-source model',cls:'ci'},{k:'Vo',label:'Open-circuit voltage a–b',cls:'cv'},{k:'Isc',label:'Short-circuit current a–b',cls:'ci'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const E=pol(sE.get(),sA.get()), Z=new C(sR.get(),sX.get()), ZL=new C(sRL.get(),sXL.get());
    const Is=E.div(Z);
    const Iv=E.div(Z.add(ZL));                       // series loop
    const Ii=Is.mul(Z.div(Z.add(ZL)));               // current divider
    svg.innerHTML='';
    phasorBox(svg,10,10,265,310,'Voltages',[
      {z:E,cls:'sv',fcls:'fv',tcls:'tv',label:'E'},
      {z:Is.mul(Z),cls:'sy',fcls:'fy',tcls:'ty',label:'I·Z',dash:true},
      {z:Iv.mul(ZL),cls:'sg',fcls:'fg',tcls:'tg',label:'load V'}]);
    phasorBox(svg,285,10,265,310,'Currents',[
      {z:Is,cls:'si',fcls:'fi',tcls:'ti',label:'I = E/Z'},
      {z:Iv,cls:'sp',fcls:'fp',tcls:'tp',label:'load I'}]);
    ro.set('I',Is.polarStr(3)+' A');ro.set('Iv',Iv.polarStr(3)+' A');ro.set('Ii',Ii.polarStr(3)+' A');
    ro.set('Vo',E.polarStr(3)+' V');ro.set('Isc',Is.polarStr(3)+' A');
    msg.innerHTML='The two sources are <b>different circuits inside</b> but identical from the outside: same open-circuit voltage <b>E = I·Z</b>, same short-circuit current <b>I = E/Z</b>, and so <b>the same load current</b> ('+Iv.polarStr(3)+' A). One caution: the <i>power wasted inside</i> the source is not the same in the two models.';
  }
  draw();
};

/* ================= two-mesh solver ================= */
Widgets['l3-mesh']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,340);
  const s1=W.slider(ctrl,{label:'E₁ (angle 0°)',min:0,max:50,step:1,value:31,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const s2=W.slider(ctrl,{label:'E₂ magnitude',min:0,max:50,step:1,value:16,fmt:v=>v.toFixed(0)+' V',onInput:draw});
  const s2a=W.slider(ctrl,{label:'E₂ angle',min:-180,max:180,step:5,value:90,fmt:v=>v.toFixed(0)+'°',onInput:draw});
  const sR1=W.slider(ctrl,{label:'Z₁ resistance',min:1,max:15,step:1,value:4,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sX1=W.slider(ctrl,{label:'Z₁ reactance',min:-10,max:10,step:1,value:3,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  const sX2=W.slider(ctrl,{label:'Z₂ reactance',min:-15,max:15,step:1,value:-4,fmt:v=>(v>=0?'+j':'−j')+Math.abs(v).toFixed(0)+' Ω',onInput:draw});
  const sR3=W.slider(ctrl,{label:'Z₃ resistance',min:1,max:15,step:1,value:6,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const ro=W.readouts(right,[{k:'D',label:'determinant Δ',cls:''},{k:'I1',label:'mesh current I₁',cls:'ci'},{k:'I2',label:'mesh current I₂',cls:'cg'},{k:'Iz2',label:'current in Z₂ = I₁ − I₂',cls:'cy'},{k:'Vz2',label:'voltage across Z₂',cls:'cv'},{k:'k1',label:'KVL check, mesh 1 (should be 0)'},{k:'k2',label:'KVL check, mesh 2 (should be 0)'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  function draw(){
    const E1=pol(s1.get(),0), E2=pol(s2.get(),s2a.get());
    const Z1=new C(sR1.get(),sX1.get()), Z2=new C(0,sX2.get()), Z3=new C(sR3.get(),0);
    const a=Z1.add(Z2), b=Z2.scale(-1), d=Z2.add(Z3);
    const D=a.mul(d).sub(b.mul(b));
    const r1=E1, r2=E2.scale(-1);
    const I1=r1.mul(d).sub(b.mul(r2)).div(D), I2=a.mul(r2).sub(b.mul(r1)).div(D);
    const Iz=I1.sub(I2), Vz=Iz.mul(Z2);
    const k1=E1.sub(I1.mul(Z1)).sub(Iz.mul(Z2));            // E1 - I1 Z1 - (I1-I2) Z2
    const k2=Iz.mul(Z2).sub(I2.mul(Z3)).sub(E2);            // (I1-I2) Z2 ... mesh 2: (I2-I1)Z2 + I2 Z3 + E2 = 0
    const k2b=I2.sub(I1).mul(Z2).add(I2.mul(Z3)).add(E2);
    svg.innerHTML='';
    phasorBox(svg,10,10,540,320,'Mesh currents as phasors (amperes)',[
      {z:I1,cls:'si',fcls:'fi',tcls:'ti',label:'I₁'},
      {z:I2,cls:'sg',fcls:'fg',tcls:'tg',label:'I₂'},
      {z:Iz,cls:'sy',fcls:'fy',tcls:'ty',label:'I₁ − I₂',dash:true}]);
    ro.set('D',D.rect(3));ro.set('I1',I1.polarStr(3)+' A');ro.set('I2',I2.polarStr(3)+' A');
    ro.set('Iz2',Iz.polarStr(3)+' A');ro.set('Vz2',Vz.polarStr(3)+' V');
    ro.set('k1',W.fix(k1.abs(),3)+' V');ro.set('k2',W.fix(k2b.abs(),3)+' V');
    msg.innerHTML='Mesh 1 and mesh 2 share Z₂, so the <b>off-diagonal</b> terms are −Z₂. Try setting E₂ = 0: the right-hand source disappears and I₂ is only what leaks through Z₂ from mesh 1. Both KVL checks stay at zero because the solver satisfies <b>both</b> loop equations at once.';
  }
  draw();
};

/* ================= delta - wye ================= */
Widgets['l3-dy']=function(body){
  const {left,right,ctrl}=W.layout(body);
  const svg=W.canvas(left,560,340);
  const sAB=W.slider(ctrl,{label:'Z_ab',min:5,max:100,step:1,value:30,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sBC=W.slider(ctrl,{label:'Z_bc',min:5,max:100,step:1,value:30,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  const sCA=W.slider(ctrl,{label:'Z_ca',min:5,max:100,step:1,value:60,fmt:v=>v.toFixed(0)+' Ω',onInput:draw});
  W.button(ctrl,'Make Δ balanced (all 30 Ω)',()=>{sAB.set(30);sBC.set(30);sCA.set(30);draw();});
  const ro=W.readouts(right,[{k:'Za',label:'Y arm Z_a = Z_ab·Z_ca / ΣZ',cls:'cr'},{k:'Zb',label:'Y arm Z_b = Z_ab·Z_bc / ΣZ',cls:'cg'},{k:'Zc',label:'Y arm Z_c = Z_bc·Z_ca / ΣZ',cls:'cpu'},
    {k:'a1',label:'a–b seen in Δ'},{k:'a2',label:'a–b seen in Y  (Z_a+Z_b)'},{k:'b1',label:'b–c seen in Δ'},{k:'b2',label:'b–c seen in Y  (Z_b+Z_c)'},{k:'c1',label:'c–a seen in Δ'},{k:'c2',label:'c–a seen in Y  (Z_c+Z_a)'}]);
  const msg=W.el('div',{class:'verdict'});right.appendChild(msg);
  const par=(x,y)=>x*y/(x+y);
  function draw(){
    const ab=sAB.get(),bc=sBC.get(),ca=sCA.get(),S=ab+bc+ca;
    const Za=ab*ca/S,Zb=ab*bc/S,Zc=bc*ca/S;
    svg.innerHTML='';
    // delta (left)
    const A=[140,62],B=[40,262],Cc=[240,262];
    const edge=(p,q,txt,cls)=>{svg.appendChild(W.sv('line',{x1:p[0],y1:p[1],x2:q[0],y2:q[1],class:'w'}));T(svg,(p[0]+q[0])/2+(q===B?-10:0),(p[1]+q[1])/2+(p===B?22:0),txt,'s b '+cls,'middle');};
    svg.appendChild(W.sv('line',{x1:A[0],y1:A[1],x2:B[0],y2:B[1],class:'sr'}));
    svg.appendChild(W.sv('line',{x1:B[0],y1:B[1],x2:Cc[0],y2:Cc[1],class:'sg'}));
    svg.appendChild(W.sv('line',{x1:Cc[0],y1:Cc[1],x2:A[0],y2:A[1],class:'spu'}));
    T(svg,66,150,'Z_ab = '+ab+' Ω','s b tr','end');T(svg,140,288,'Z_bc = '+bc+' Ω','s b tg','middle');T(svg,216,150,'Z_ca = '+ca+' Ω','s b tpu','start');
    [[A,'a'],[B,'b'],[Cc,'c']].forEach(([p,n])=>{svg.appendChild(W.sv('circle',{cx:p[0],cy:p[1],r:5,class:'w fs'}));T(svg,p[0]+(n==='b'?-14:n==='c'?14:0),p[1]+(n==='a'?-12:5),n,'s b','middle');});
    T(svg,140,24,'Δ network','s b','middle');
    // wye (right)
    const o=[420,175],a=[420,60],b=[340,250],c=[500,250];
    svg.appendChild(W.sv('line',{x1:a[0],y1:a[1],x2:o[0],y2:o[1],class:'sr'}));
    svg.appendChild(W.sv('line',{x1:b[0],y1:b[1],x2:o[0],y2:o[1],class:'sg'}));
    svg.appendChild(W.sv('line',{x1:c[0],y1:c[1],x2:o[0],y2:o[1],class:'spu'}));
    svg.appendChild(W.sv('circle',{cx:o[0],cy:o[1],r:4,class:'fw'}));
    T(svg,432,118,'Z_a = '+fmt(Za,3)+' Ω','s b tr','start');T(svg,364,214,'Z_b = '+fmt(Zb,3)+' Ω','s b tg','end');T(svg,476,214,'Z_c = '+fmt(Zc,3)+' Ω','s b tpu','start');
    [[a,'a'],[b,'b'],[c,'c']].forEach(([p,n])=>{svg.appendChild(W.sv('circle',{cx:p[0],cy:p[1],r:5,class:'w fs'}));T(svg,p[0]+(n==='b'?-14:n==='c'?14:0),p[1]+(n==='a'?-12:5),n,'s b','middle');});
    T(svg,420,26,'Y network','s b','middle');
    T(svg,280,318,'Same terminals, same resistance between every pair','s m','middle');
    ro.set('Za',fmt(Za,3)+' Ω');ro.set('Zb',fmt(Zb,3)+' Ω');ro.set('Zc',fmt(Zc,3)+' Ω');
    const ab2=par(ab,bc+ca),bc2=par(bc,ab+ca),ca2=par(ca,ab+bc);
    ro.set('a1',fmt(ab2,4)+' Ω');ro.set('a2',fmt(Za+Zb,4)+' Ω');ro.set('b1',fmt(bc2,4)+' Ω');ro.set('b2',fmt(Zb+Zc,4)+' Ω');ro.set('c1',fmt(ca2,4)+' Ω');ro.set('c2',fmt(Zc+Za,4)+' Ω');
    const bal=Math.abs(ab-bc)<1e-9&&Math.abs(bc-ca)<1e-9;
    msg.innerHTML=bal?'<b>Balanced Δ:</b> every arm of the Y is exactly <b>Z<sub>Δ</sub>/3</b> ('+fmt(Za,3)+' Ω). Each Y arm is the product of the two Δ resistors that <i>touch</i> its terminal, over the sum of all three.':
      'Each Y arm sits at one terminal and equals the <b>product of the two Δ resistors that touch that terminal</b> divided by the <b>sum of all three</b>. The paired readouts agree to the last digit, which is the proof that the two networks are interchangeable from outside.';
  }
  draw();
};
})();
