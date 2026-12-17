/* Shared helpers for all interactive widgets.  No dependencies. */
(function(){
'use strict';
const NS='http://www.w3.org/2000/svg';
const W={};
window.W=W; window.Widgets=window.Widgets||{};

/* ---------- DOM helpers ---------- */
W.el=function(tag,attrs,kids){
  const e=document.createElement(tag);
  if(attrs) for(const k in attrs){
    if(k==='class') e.className=attrs[k];
    else if(k==='html') e.innerHTML=attrs[k];
    else if(k==='text') e.textContent=attrs[k];
    else if(k.startsWith('on')) e.addEventListener(k.slice(2),attrs[k]);
    else e.setAttribute(k,attrs[k]);
  }
  (kids||[]).forEach(c=>e.appendChild(typeof c==='string'?document.createTextNode(c):c));
  return e;
};
W.sv=function(tag,attrs,kids){
  const e=document.createElementNS(NS,tag);
  if(attrs) for(const k in attrs){
    if(k==='text') e.textContent=attrs[k];
    else if(k==='class') e.setAttribute('class',attrs[k]);
    else e.setAttribute(k,attrs[k]);
  }
  (kids||[]).forEach(c=>e.appendChild(c));
  return e;
};

/* ---------- number formatting ---------- */
W.trim=function(x,d){ d=d==null?3:d; let s=Number(x).toPrecision(d); if(s.indexOf('e')>=0) return String(Number(s)); return String(parseFloat(s)); };
W.fix=function(x,d){ return (Math.abs(x)<5*Math.pow(10,-d-1)?0:x).toFixed(d); };
W.eng=function(x,d,unit){
  d=d||3; unit=unit||'';
  if(x===0||!isFinite(x)) return (x===0?'0':String(x))+(unit?' '+unit:'');
  const pre=['p','n','µ','m','','k','M','G'];
  let e=Math.floor(Math.log10(Math.abs(x))/3); e=Math.max(-4,Math.min(3,e));
  const v=x/Math.pow(10,3*e);
  return W.trim(v,d)+' '+pre[e+4]+unit;
};
W.deg=function(rad){ return rad*180/Math.PI; };
W.rad=function(deg){ return deg*Math.PI/180; };

/* ---------- complex numbers ---------- */
class C{
  constructor(re,im){this.re=re;this.im=im||0;}
  static polar(r,thDeg){const t=thDeg*Math.PI/180;return new C(r*Math.cos(t),r*Math.sin(t));}
  add(o){return new C(this.re+o.re,this.im+o.im);}
  sub(o){return new C(this.re-o.re,this.im-o.im);}
  mul(o){o=C.of(o);return new C(this.re*o.re-this.im*o.im,this.re*o.im+this.im*o.re);}
  div(o){o=C.of(o);const d=o.re*o.re+o.im*o.im;return new C((this.re*o.re+this.im*o.im)/d,(this.im*o.re-this.re*o.im)/d);}
  scale(k){return new C(this.re*k,this.im*k);}
  conj(){return new C(this.re,-this.im);}
  inv(){return new C(1,0).div(this);}
  abs(){return Math.hypot(this.re,this.im);}
  arg(){return Math.atan2(this.im,this.re);}
  argDeg(){return this.arg()*180/Math.PI;}
  static of(x){return x instanceof C?x:new C(x,0);}
  rect(d){d=d==null?3:d;const s=this.im<0?'−':'+';return W.trim(this.re,d)+' '+s+' j'+W.trim(Math.abs(this.im),d);}
  polarStr(d){d=d==null?3:d;return W.trim(this.abs(),d)+' ∠ '+W.trim(this.argDeg(),d)+'°';}
}
W.C=C;
W.parallel=function(a,b){a=C.of(a);b=C.of(b);return a.mul(b).div(a.add(b));};

/* ---------- controls ---------- */
/* slider: opts {label,min,max,step,value,log,fmt,onInput} */
W.slider=function(parent,o){
  const id='s'+Math.random().toString(36).slice(2,8);
  const wrap=W.el('div',{class:'ctrl'});
  const lab=W.el('label',{for:id,html:o.label});
  const rng=W.el('input',{type:'range',id:id,min:o.log?0:o.min,max:o.log?1000:o.max,step:o.log?1:(o.step||'any')});
  const out=W.el('output');
  wrap.appendChild(lab);wrap.appendChild(rng);wrap.appendChild(out);
  parent.appendChild(wrap);
  const toVal=t=>o.log?o.min*Math.pow(o.max/o.min,t/1000):parseFloat(t);
  const toPos=v=>o.log?1000*Math.log(v/o.min)/Math.log(o.max/o.min):v;
  let val=o.value;
  rng.value=toPos(val);
  const show=()=>{out.textContent=o.fmt?o.fmt(val):W.trim(val);};
  show();
  rng.addEventListener('input',()=>{val=toVal(rng.value);if(o.step&&!o.log){val=Math.round(val/o.step)*o.step;}show();o.onInput&&o.onInput(val);});
  return {get:()=>val,set:(v)=>{val=v;rng.value=toPos(v);show();},el:wrap,input:rng};
};
/* segmented button group: opts [{k,t}] */
W.seg=function(parent,opts,initial,cb){
  const g=W.el('div',{class:'seg'});
  let cur=initial;
  const btns=opts.map(o=>{
    const b=W.el('button',{type:'button',text:o.t});
    b.addEventListener('click',()=>{cur=o.k;sync();cb&&cb(cur);});
    g.appendChild(b);return {b,k:o.k};
  });
  const sync=()=>btns.forEach(x=>x.b.classList.toggle('on',x.k===cur));
  sync();parent.appendChild(g);
  return {get:()=>cur,set:(k)=>{cur=k;sync();},el:g};
};
W.button=function(parent,text,cb,cls){
  const b=W.el('button',{type:'button',class:'btn '+(cls||''),text:text});
  b.addEventListener('click',cb);parent.appendChild(b);return b;
};
/* readout tiles: items [{k,label,cls}] -> {set(k,text)} */
W.readouts=function(parent,items){
  const g=W.el('div',{class:'readout'});
  const map={};
  items.forEach(it=>{
    const b=W.el('b',{text:'—'});
    if(it.cls) b.className=it.cls;
    const d=W.el('div',{class:'ro'},[W.el('small',{text:it.label}),b]);
    g.appendChild(d);map[it.k]=b;
  });
  parent.appendChild(g);
  return {set:(k,t)=>{if(map[k])map[k].textContent=t;}};
};
W.legend=function(parent,items){
  const l=W.el('div',{class:'legend'});
  items.forEach(it=>{const s=W.el('span');const i=W.el('i');i.style.background=it.color;s.appendChild(i);s.appendChild(document.createTextNode(it.text));l.appendChild(s);});
  parent.appendChild(l);return l;
};

/* ---------- ticks ---------- */
W.niceTicks=function(min,max,n){
  n=n||6;
  const range=max-min;if(range<=0)return [min];
  const raw=range/n,mag=Math.pow(10,Math.floor(Math.log10(raw))),r=raw/mag;
  const step=(r<1.5?1:r<3?2:r<7?5:10)*mag;
  const out=[];for(let v=Math.ceil(min/step-1e-9)*step;v<=max+step*1e-6;v+=step)out.push(Math.abs(v)<step*1e-9?0:parseFloat(v.toPrecision(12)));
  return out;
};

/* ---------- Plot ---------- */
class Plot{
  constructor(parent,o){
    this.o=Object.assign({w:640,h:300,ml:50,mr:16,mt:14,mb:36,grid:true,xlog:false,ylog:false,xlabel:'',ylabel:''},o);
    const p=this.o;
    this.svg=W.sv('svg',{viewBox:`0 0 ${p.w} ${p.h}`,class:'wsvg',role:'img'});
    this.bg=W.sv('g');this.dyn=W.sv('g');
    this.svg.appendChild(this.bg);this.svg.appendChild(this.dyn);
    parent.appendChild(this.svg);
    this.x0=p.ml;this.x1=p.w-p.mr;this.y0=p.h-p.mb;this.y1=p.mt;
    this.drawAxes();
  }
  X(x){const p=this.o;const t=p.xlog?(Math.log10(x)-Math.log10(p.xmin))/(Math.log10(p.xmax)-Math.log10(p.xmin)):(x-p.xmin)/(p.xmax-p.xmin);return this.x0+t*(this.x1-this.x0);}
  Y(y){const p=this.o;const t=p.ylog?(Math.log10(y)-Math.log10(p.ymin))/(Math.log10(p.ymax)-Math.log10(p.ymin)):(y-p.ymin)/(p.ymax-p.ymin);return this.y0-t*(this.y0-this.y1);}
  setRange(xmin,xmax,ymin,ymax){const p=this.o;p.xmin=xmin;p.xmax=xmax;p.ymin=ymin;p.ymax=ymax;this.drawAxes();}
  drawAxes(){
    const p=this.o,g=this.bg;while(g.firstChild)g.removeChild(g.firstChild);
    const xt=p.xticks||(p.xlog?this.decades(p.xmin,p.xmax):W.niceTicks(p.xmin,p.xmax,p.xn||7));
    const yt=p.yticks||(p.ylog?this.decades(p.ymin,p.ymax):W.niceTicks(p.ymin,p.ymax,p.yn||5));
    const xf=p.xfmt||(p.xlog?(v=>W.eng(v,2).replace(' ','')):(v=>W.trim(v,4)));
    const yf=p.yfmt||(p.ylog?(v=>W.eng(v,2).replace(' ','')):(v=>W.trim(v,4)));
    if(p.grid){
      xt.forEach(v=>{const x=this.X(v);g.appendChild(W.sv('line',{x1:x,y1:this.y0,x2:x,y2:this.y1,class:'gr'}));});
      yt.forEach(v=>{const y=this.Y(v);g.appendChild(W.sv('line',{x1:this.x0,y1:y,x2:this.x1,y2:y,class:'gr'}));});
    }
    // zero axes
    if(!p.xlog&&p.ymin<0&&p.ymax>0)g.appendChild(W.sv('line',{x1:this.x0,y1:this.Y(0),x2:this.x1,y2:this.Y(0),class:'ax'}));
    if(!p.ylog&&p.xmin<0&&p.xmax>0)g.appendChild(W.sv('line',{x1:this.X(0),y1:this.y0,x2:this.X(0),y2:this.y1,class:'ax'}));
    g.appendChild(W.sv('rect',{x:this.x0,y:this.y1,width:this.x1-this.x0,height:this.y0-this.y1,class:'ax'}));
    xt.forEach(v=>{const x=this.X(v);if(x<this.x0-1||x>this.x1+1)return;g.appendChild(W.sv('text',{x:x,y:this.y0+15,'text-anchor':'middle',class:'s m',text:xf(v)}));});
    yt.forEach(v=>{const y=this.Y(v);if(y>this.y0+1||y<this.y1-1)return;g.appendChild(W.sv('text',{x:this.x0-6,y:y+4,'text-anchor':'end',class:'s m',text:yf(v)}));});
    if(p.xlabel)g.appendChild(W.sv('text',{x:(this.x0+this.x1)/2,y:p.h-5,'text-anchor':'middle',class:'s m',text:p.xlabel}));
    if(p.ylabel){const t=W.sv('text',{x:12,y:(this.y0+this.y1)/2,'text-anchor':'middle',class:'s m',text:p.ylabel,transform:`rotate(-90 12 ${(this.y0+this.y1)/2})`});g.appendChild(t);}
  }
  decades(a,b){const o=[];for(let e=Math.ceil(Math.log10(a)-1e-9);e<=Math.floor(Math.log10(b)+1e-9);e++)o.push(Math.pow(10,e));return o;}
  clear(){while(this.dyn.firstChild)this.dyn.removeChild(this.dyn.firstChild);}
  clip(v,lo,hi){return Math.max(lo,Math.min(hi,v));}
  path(pts,cls){
    let d='';pts.forEach((q,i)=>{if(q==null||!isFinite(q[0])||!isFinite(q[1])){d+='';return;}const y=this.clip(this.Y(q[1]),this.y1-30,this.y0+30);d+=(d===''||pts[i-1]==null?'M':'L')+this.X(q[0]).toFixed(1)+' '+y.toFixed(1);});
    const e=W.sv('path',{d:d,class:cls||'sv'});this.dyn.appendChild(e);return e;
  }
  fn(f,cls,n){const p=this.o;n=n||240;const pts=[];for(let k=0;k<=n;k++){const t=k/n;const x=p.xlog?p.xmin*Math.pow(p.xmax/p.xmin,t):p.xmin+t*(p.xmax-p.xmin);pts.push([x,f(x)]);}return this.path(pts,cls);}
  area(pts,y0,cls){
    let d='M'+this.X(pts[0][0]).toFixed(1)+' '+this.Y(y0).toFixed(1);
    pts.forEach(q=>{d+='L'+this.X(q[0]).toFixed(1)+' '+this.Y(q[1]).toFixed(1);});
    d+='L'+this.X(pts[pts.length-1][0]).toFixed(1)+' '+this.Y(y0).toFixed(1)+'Z';
    const e=W.sv('path',{d:d,class:cls||'fillv'});this.dyn.appendChild(e);return e;
  }
  fnArea(f,x0,x1,y0,cls,n){n=n||120;const pts=[];for(let k=0;k<=n;k++){const x=x0+(x1-x0)*k/n;pts.push([x,f(x)]);}return this.area(pts,y0,cls);}
  vline(x,cls){const e=W.sv('line',{x1:this.X(x),y1:this.y0,x2:this.X(x),y2:this.y1,class:cls||'sm dash'});this.dyn.appendChild(e);return e;}
  hline(y,cls){const e=W.sv('line',{x1:this.x0,y1:this.Y(y),x2:this.x1,y2:this.Y(y),class:cls||'sm dash'});this.dyn.appendChild(e);return e;}
  seg(x1,y1,x2,y2,cls){const e=W.sv('line',{x1:this.X(x1),y1:this.Y(y1),x2:this.X(x2),y2:this.Y(y2),class:cls||'sm'});this.dyn.appendChild(e);return e;}
  dot(x,y,cls,r){const e=W.sv('circle',{cx:this.X(x),cy:this.Y(y),r:r||5,class:cls||'fy'});this.dyn.appendChild(e);return e;}
  text(x,y,s,cls,anchor){const e=W.sv('text',{x:this.X(x),y:this.Y(y),class:cls||'s','text-anchor':anchor||'start',text:s});this.dyn.appendChild(e);return e;}
  textPx(x,y,s,cls,anchor){const e=W.sv('text',{x:x,y:y,class:cls||'s','text-anchor':anchor||'start',text:s});this.dyn.appendChild(e);return e;}
  arrow(x1,y1,x2,y2,cls,fillcls){
    const X1=this.X(x1),Y1=this.Y(y1),X2=this.X(x2),Y2=this.Y(y2);
    W.arrowPx(this.dyn,X1,Y1,X2,Y2,cls||'sy',fillcls||'fy');
  }
}
W.Plot=Plot;

/* draw an arrow in pixel coordinates on an svg group */
W.arrowPx=function(g,x1,y1,x2,y2,cls,fcls,head){
  head=head||9;const a=Math.atan2(y2-y1,x2-x1);const L=Math.hypot(x2-x1,y2-y1);
  if(L<1)return;
  const bx=x2-head*Math.cos(a),by=y2-head*Math.sin(a);
  g.appendChild(W.sv('line',{x1:x1,y1:y1,x2:bx,y2:by,class:cls}));
  const px=-Math.sin(a)*head*.42,py=Math.cos(a)*head*.42;
  g.appendChild(W.sv('polygon',{points:`${x2},${y2} ${bx+px},${by+py} ${bx-px},${by-py}`,class:fcls||'fy'}));
};

/* a bare svg canvas with viewBox for custom drawings */
W.canvas=function(parent,w,h,cls){
  const s=W.sv('svg',{viewBox:`0 0 ${w} ${h}`,class:cls||'wsvg',role:'img'});
  parent.appendChild(s);return s;
};

/* ---------- animation that only runs while visible ---------- */
W.animate=function(root,fn){
  let run=false,last=0,t=0,paused=false;
  const reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce)paused=true;
  const step=now=>{
    if(!run)return;
    const dt=Math.min(.05,(now-last)/1000);last=now;
    if(!paused){t+=dt;fn(dt,t);}
    requestAnimationFrame(step);
  };
  const start=()=>{run=true;last=performance.now();requestAnimationFrame(step);};
  if('IntersectionObserver' in window){
    new IntersectionObserver(es=>{const v=es[0].isIntersecting;if(v&&!run)start();else if(!v)run=false;},{threshold:.05}).observe(root);
  }else start();
  fn(0,t);
  return {pause:()=>{paused=true;},play:()=>{paused=false;},toggle:()=>{paused=!paused;return !paused;},isPaused:()=>paused,get t(){return t;},set t(v){t=v;}};
};
W.playPause=function(parent,anim){
  const b=W.el('button',{type:'button',class:'btn',text:anim.isPaused()?'▶ Play':'⏸ Pause'});
  b.addEventListener('click',()=>{const playing=anim.toggle();b.textContent=playing?'⏸ Pause':'▶ Play';});
  parent.appendChild(b);return b;
};

/* ---------- layout skeleton for a typical widget ---------- */
/* returns {left,right,ctrl} : left = plots column, right = controls + readouts */
W.layout=function(body){
  const g=W.el('div',{class:'wgrid'});
  const left=W.el('div',{class:'wcol'}),right=W.el('div',{class:'wcol'});
  const ctrl=W.el('div',{class:'ctrls'});
  right.appendChild(ctrl);
  g.appendChild(left);g.appendChild(right);body.appendChild(g);
  return {left:left,right:right,ctrl:ctrl};
};

/* ---------- waveform sample helpers ---------- */
W.linspace=function(a,b,n){const o=[];for(let i=0;i<=n;i++)o.push(a+(b-a)*i/n);return o;};
})();
