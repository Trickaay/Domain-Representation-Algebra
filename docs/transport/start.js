"use strict";
function render(focus,drag=false){
  const i=groups.findIndex(g=>g[0]===page),[key,name,headline,info]=groups[i];
  const id=focus?.id,box=$('body');
  const expanded=box.querySelector('details')?.open;
  S.u=Math.floor(S.cell/9); S.v=S.cell%9;
  const fresh=document.createElement('div');
  fresh.innerHTML=pages[page]();
  if(id&&drag){
    // Move siblings only during a range drag to keep the browser's pointer capture.
    const patch=(before,after)=>{
      if(before===focus){
        before.setAttribute('aria-valuetext',after.getAttribute('aria-valuetext'));
        return;
      }
      if(before.contains(focus)){
        const old=[...before.childNodes],now=[...after.childNodes];
        if(old.length===now.length&&old.findIndex(t=>t.contains(focus))===now.findIndex(t=>t===after.querySelector('#'+id)||t.contains(after.querySelector('#'+id)))){
          for(let j=0;j<old.length;j++)patch(old[j],now[j]);
          return;
        }
      }
      if(before===box){box.replaceChildren(...after.childNodes)}else before.replaceWith(after);
    };
    patch(box,fresh);
  }else box.replaceChildren(...fresh.childNodes);
  if(expanded&&id&&box.querySelector('details'))box.querySelector('details').open=true;
  if(id&&$(id)&&document.activeElement!==$(id))$(id).focus({preventScroll:true});
  if(!focus){
    const nb=j=>groups[mod(j,groups.length)];
    $('nav').innerHTML=groups.map(([k,t],j)=>`<a href="#${k}" ${k===key?'aria-current="page"':''}><b>${String(j).padStart(2,'0')}</b>${t}</a>`).join('');
    $('intro').innerHTML=`<div><div class="ticker">Synthetic tests &nbsp; / &nbsp; ${String(i).padStart(2,'0')} &nbsp; ${name}</div><h1>${headline}</h1></div><p>${info}</p>`;
    $('next').innerHTML=`<a href="#${nb(i-1)[0]}">← &nbsp;${nb(i-1)[1]}</a><a href="#${nb(i+1)[0]}"><span>NEXT</span>${nb(i+1)[1]} &nbsp;→</a>`;
    document.title=name+' · Following a wave · Cross Dynamics';
  }
}
function change(el){
  const {key,value,action}=el.dataset;
  if(action){
    actions[action]();
    if(['cell','toDomains','toHarmonics','pathDomains'].includes(action))return;
  }else if(key){
    const v=value??el.value,old=S[key];
    S[key]=typeof old==='number'?Number(v):v;
    if(key==='route')S.step=round(S.step*(D.routes[v].length-1)/(D.routes[old].length-1));
    if(key==='count')S.site=min(S.site,S.count-1);
    if(key==='u'||key==='v')S.cell=9*S.u+S.v;
    if(key==='trial')S.point=D.trials[S.trial].rows.findIndex(r=>r.bin===D.trials[S.trial].maxima[0]);
    if(key==='hits'&&S.hits&&!D.joint[S.channel][3].some(Boolean))stepChannel(1);
  }else return;
  render(el,el.type==='range');
}
$('body').addEventListener('input',e=>{if(e.target.type==='range')change(e.target)});
$('body').addEventListener('change',e=>{if(e.target.tagName==='SELECT')change(e.target)});
$('body').addEventListener('click',e=>{const b=e.target.closest('button');if(b)change(b)});
function route(){
  const hash=location.hash.slice(1);
  if(hash==='reading'&&$('body').childElementCount)return;
  page=hash==='forecast'?'domains':groups.some(g=>g[0]===hash)?hash:'fibres';
  render();
  if(hash==='reading')$('reading').scrollIntoView();
  else if(hash==='forecast')$('forecasts').scrollIntoView();
  else window.scrollTo(0,0);
}
S.point=D.trials[0].rows.findIndex(r=>r.bin===D.trials[0].maxima[0]);
window.addEventListener('hashchange',route);
route();
