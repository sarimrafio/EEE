/* Site core: theme, TOC + scrollspy, KaTeX, widgets bootstrap, quizzes, progress. */
(function(){
'use strict';
const store={
  get(k,d){try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v);}catch(e){return d;}},
  set(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
};

/* ---------- theme ---------- */
function applyTheme(t){document.documentElement.setAttribute('data-theme',t);const b=document.getElementById('themebtn');if(b)b.textContent=t==='dark'?'☀':'🌙';}
applyTheme(store.get('acs-theme','dark'));
document.addEventListener('DOMContentLoaded',()=>{
  const tb=document.getElementById('themebtn');
  if(tb){applyTheme(document.documentElement.getAttribute('data-theme'));tb.addEventListener('click',()=>{const n=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';store.set('acs-theme',n);applyTheme(n);});}

  /* ---------- math ---------- */
  if(window.renderMathInElement){
    try{
      renderMathInElement(document.body,{
        delimiters:[{left:'$$',right:'$$',display:true},{left:'\\[',right:'\\]',display:true},{left:'$',right:'$',display:false},{left:'\\(',right:'\\)',display:false}],
        throwOnError:false,ignoredTags:['script','noscript','style','textarea','pre','code','svg']
      });
    }catch(e){console.warn('math render failed',e);}
  }

  /* ---------- widgets ---------- */
  document.querySelectorAll('.widget[data-w]').forEach(w=>{
    const name=w.getAttribute('data-w');
    const head=W.el('div',{class:'wh'},[W.el('span',{class:'tag',text:'Interactive'}),W.el('span',{class:'wt',text:w.getAttribute('data-title')||name})]);
    const body=W.el('div',{class:'wb'});
    const d=w.getAttribute('data-desc');
    if(d)body.appendChild(W.el('p',{class:'desc',html:d}));
    w.appendChild(head);w.appendChild(body);
    const f=window.Widgets&&window.Widgets[name];
    if(f){try{f(body,w);}catch(e){console.error('widget '+name,e);body.appendChild(W.el('p',{class:'note',text:'(This widget failed to load: '+e.message+')'}));}}
    else body.appendChild(W.el('p',{class:'note',text:'Widget "'+name+'" not found.'}));
    /* widgets may contain $..$ in labels: re-run math only on static desc */
    if(window.renderMathInElement){try{renderMathInElement(body,{delimiters:[{left:'$',right:'$',display:false}],throwOnError:false,ignoredTags:['svg','script','style']});}catch(e){}}
  });

  /* ---------- TOC ---------- */
  const toc=document.getElementById('toc');
  const secs=[...document.querySelectorAll('main.content section.sec')];
  if(toc&&secs.length){
    const h=document.createElement('h4');h.textContent='On this page';toc.appendChild(h);
    const links=[];
    secs.forEach(s=>{
      const h2=s.querySelector('h2');if(!h2)return;
      const num=h2.querySelector('.n');const title=h2.textContent.replace(num?num.textContent:'','').trim();
      const a=document.createElement('a');a.href='#'+s.id;a.textContent=(num?num.textContent+'. ':'')+title;toc.appendChild(a);links.push({a,s});
    });
    if('IntersectionObserver' in window){
      const io=new IntersectionObserver(es=>{
        es.forEach(e=>{if(e.isIntersecting){links.forEach(l=>l.a.classList.toggle('on',l.s===e.target));}});
      },{rootMargin:'-20% 0px -70% 0px'});
      links.forEach(l=>io.observe(l.s));
    }
    toc.addEventListener('click',e=>{if(e.target.tagName==='A')toc.classList.remove('open');});
  }
  const tbtn=document.getElementById('tocbtn');
  if(tbtn&&toc)tbtn.addEventListener('click',()=>toc.classList.toggle('open'));

  /* ---------- quizzes ---------- */
  document.querySelectorAll('.quizset').forEach(set=>{
    const qs=[...set.querySelectorAll('.quiz')];let correct=0,answered=0;
    const sc=set.querySelector('.score');
    qs.forEach(q=>{
      const ans=q.getAttribute('data-ans');
      q.querySelectorAll('.opts button').forEach(b=>{
        b.addEventListener('click',()=>{
          if(q.classList.contains('done'))return;
          q.classList.add('done');answered++;
          const ok=b.getAttribute('data-k')===ans;if(ok)correct++;
          q.querySelectorAll('.opts button').forEach(x=>{x.disabled=true;if(x.getAttribute('data-k')===ans)x.classList.add('ok');});
          if(!ok)b.classList.add('no');
          if(sc)sc.textContent='Score: '+correct+' / '+answered+(answered===qs.length?'  — done!':'');
        });
      });
    });
  });

  /* ---------- progress ---------- */
  const lec=document.body.getAttribute('data-lecture');
  const studied=store.get('acs-studied',[]);
  const tog=document.getElementById('studied');
  if(tog&&lec){
    const upd=()=>{const s=store.get('acs-studied',[]);tog.textContent=s.indexOf(lec)>=0?'✓ Marked as studied (click to undo)':'Mark this lecture as studied';tog.classList.toggle('primary',s.indexOf(lec)<0);};
    upd();
    tog.addEventListener('click',()=>{let s=store.get('acs-studied',[]);const i=s.indexOf(lec);if(i>=0)s.splice(i,1);else s.push(lec);store.set('acs-studied',s);upd();});
  }
  document.querySelectorAll('.card[data-lec]').forEach(c=>{if(studied.indexOf(c.getAttribute('data-lec'))>=0)c.classList.add('studied');});
});
})();
