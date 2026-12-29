"use strict";
// The state is local to this file view. No measurements leave the browser.
const D=STUDY, $=id=>document.getElementById(id), T=2*Math.PI;
const {abs,sin,cos,sqrt,hypot,atan2,round,min,max,pow,PI}=Math;
const jade='#65e2c2',gold='#ffbd67',pink='#ff9aaf',lilac='#c5b5ff',sky='#a3dffc',ink='#102f39',chalk='#e9f9f6',grid='#55848c';
const seq=n=>Array.from({length:n},(_,j)=>j), sum=a=>a.reduce((s,t)=>s+t,0);
const wrap=x=>x-Math.floor(x+.5), mod=(x,n)=>((x%n)+n)%n, clamp=(x,a,b)=>max(a,min(b,x));
const fmt=(x,d=3)=>(abs(x)<.5*10**-d?0:x).toFixed(d).replace('-','−');
const pm=(x,d=3)=>(x>=.5*10**-d?'+':'')+fmt(x,d);
const deg=x=>pm(360*wrap(x),2)+'°', exp=x=>x===0?'0':x.toExponential(2).replace('-','−');
const tween=(a,b,t)=>a.map((v,i)=>v*(1-t)+b[i]*t);
const xy=(a,r,x=0,y=0)=>[x+r*cos(a),y+r*sin(a)];
const norm=a=>hypot(...a), phase=x=>[cos(T*x),sin(T*x)];
const dotprod=(x,y)=>sum(x.map((v,i)=>v*y[i]));
const zadd=(a,b)=>a.map((x,j)=>x+b[j]), sub=(a,b)=>a.map((x,j)=>x-b[j]), mul=(a,s)=>a.map(x=>x*s);
const pts=(n,f)=>seq(n+1).map(i=>f(i/n)), fix=v=>Math.round(v*100)/100;
function svg(w,h,content,alt){
  return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${alt}">${content}</svg>`;
}
function line(a,b,c=grid,w=1,dash='',op=1){
  return `<line x1="${fix(a[0])}" y1="${fix(a[1])}" x2="${fix(b[0])}" y2="${fix(b[1])}" stroke="${c}" stroke-width="${w}" opacity="${op}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
}
function path(a,c=grid,w=1,op=1,fill='none',dash=''){
  if(!a.length)return '';
  return `<path d="M${a.map(v=>fix(v[0])+','+fix(v[1])).join('L')}" stroke="${c}" stroke-linejoin="round" stroke-linecap="round" stroke-width="${w}" opacity="${op}" fill="${fill}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
}
function dot(a,r=4,c=jade,rim=ink,w=1,op=1){
  return `<circle cx="${fix(a[0])}" cy="${fix(a[1])}" r="${r}" fill="${c}" stroke="${rim}" stroke-width="${w}" opacity="${op}"/>`;
}
function rect(x,y,w,h,c=grid,r=0,op=1){
  return `<rect x="${fix(x)}" y="${fix(y)}" width="${fix(w)}" height="${fix(h)}" fill="${c}" rx="${r}" opacity="${op}"/>`;
}
function txt(x,y,t,cls='',anchor='middle'){return `<text x="${fix(x)}" y="${fix(y)}" class="${cls}" text-anchor="${anchor}">${t}</text>`}
function arrow(a,b,c=chalk,w=2){
  const g=atan2(b[1]-a[1],b[0]-a[0]);
  return line(a,b,c,w)+path([xy(g+2.6,8,...b),b,xy(g-2.6,8,...b)],c,w);
}
function camera(cx,cy,scale,yaw=.48,tilt=.48){
  return ([x,y,z])=>{
    const w=y*cos(yaw)+x*sin(yaw);
    return [cx+scale*(x*cos(yaw)-y*sin(yaw)),cy-scale*(z*cos(tilt)-w*sin(tilt)),w*cos(tilt)+z*sin(tilt)];
  };
}
function orbit(n,r,offset=0){return seq(n).map(j=>xy(T*(j/n+offset),r))}
function mesh(P,z,c=grid,op=.52){
  const r=sqrt(max(0,1-z*z));
  return path(pts(100,t=>P([...xy(T*t,r),z])),c,1,op);
}
function sphere(P,r){
  let out=dot(P([0,0,0]),r,'#173f49','#7196a1',1);
  for(let i=0;i<8;i++)out+=path(pts(64,t=>P([...xy(i*PI/8,sin(T*t)),cos(T*t)])),grid,.8,.48);
  for(let z=-.8;z<=.81;z+=.2)out+=mesh(P,z);
  return out;
}
function spherePoint(f,g){
  return [2*dotprod(f,g),2*(f[0]*g[1]-f[1]*g[0]),dotprod(f,f)-dotprod(g,g)];
}
function edge(a,b,k,r=.45){
  const d=T*(b-a)/9, h=k*r*r;
  return 2*atan2(h*sin(d),1+h*cos(d))/T;
}
function turn(seq,k,r=.45){return sum(seq.slice(1).map((b,i)=>edge(seq[i],b,k,r)))}
const groups=[
 ['sign','Sign clock','Four readings of ψ','Keep stations 0–8. Select −9, 9 or +9 for the geometry. Compare a quarter turn of the field with a reversal of a separate closed walk.'],
 ['domains','Domains','One wave in three geometries','Hold the drive and the pickup spacing fixed. The rows share a temporal frequency. A triangle changes the phase of each angular order. The observer can ask for an extra reading to identify the geometry.'],
 ['fibres','Fibres','What disappears on the sphere?','Two paths can trace the same point on the Smith sphere at every visit. Keep a phase reference and the missing difference becomes measurable.'],
 ['paths','Wave path','One wave, three views','Vary the drive or pickup spacing, then carry a signed angular order around either recorded path. The wave, sphere and four real coordinates share one calculation.'],
 ['harmonics','Harmonics','From a cell to a harmonic','Pick an address in the 9 × 9 grid. Its signed diagonal fixes the order, while the trace basis determines which degrees contribute.'],
 ['levels','Levels','Which depths carry a mode?','Turn the radial profile upside down. The two heights have the same Gaussian curvature. Odd and even harmonic degrees respond differently to the reversal.'],
 ['triangle','Triangles','A second triangle changes the test','Follow the same clock labels on two curved surfaces. The projected geodesics differ, and the direction carried around each triangle returns at a different angle.'],
 ['resonance','Response','Which frequency is the resonance?','Compare the drive sweep, the oscillation after release and the rotating background in the RFR lattice. Each one has its own readout.'],
 ['masking','Masking','When two lines become one','A nonlinear response can land on top of an existing harmonic. Change the sign of one input, or move the pickups, and compare what comes back.'],
 ['lift','Lift','Radial flow and the phase reference','Lift a two-component field to a unit spinor. Test which information survives a common phase and which readings distinguish the radial carriers.'],
 ['joint','Joint map','Where do the 256 channels go?','Each of four independent inputs supplies four coordinates. Explore how the joint harmonic basis meets the four rational directions of this Hodge example.']
];
const S={check9:0,line9:1,mode9:7,probe9:7,test9:0,clock:0,quarter:1,wind:0,sense:1,arm:1,contour:24,walkSense:1,grid9:0,reference:1,signTest:0,route:'kag',step:22,other:'edited',yaw:32,windLift:'saved',charge:2,coarse:0,medium:'sound',drive:1,gap:2/11,
  balance:75,offset:38,hand:0,layer:1,follow:1,selected:1,reverse:0,cell:40,ell:2,radius:20,side:1,
  profile:0,shape:'both',projection:0,order:1,rad:45,vertex:0,trial:0,component:0,point:0,n:11,
  count:9,site:0,polarity:1,mix:1,visibility:100,time:25,carrier:1,az:1,channel:0,hits:0};
const pages={},actions={};
let page='fibres';
const panel=s=>`<section class="panel">${s}</section>`;
const title=(a,b='')=>(b?`<div class="over">${b}</div>`:'')+`<h3>${a}</h3>`;
const note=(a,b,warning=false)=>`<div class="note ${warning?'amber':''}"><strong>${a}</strong>${b}</div>`;
const small=t=>`<p class="small">${t}</p>`;
const eq=t=>`<div class="equation">${t}</div>`;
const details=(a,b)=>`<details><summary>${a}</summary>${b}</details>`;
const stats=items=>`<div class="stats">${items.map(([a,b])=>`<div>${a}<b>${b}</b></div>`).join('')}</div>`;
const layout=(a,b)=>`<div class="layout">${a}${panel(b)}</div>`;
const halves=(a,b)=>`<div class="sub">${a}${b}</div>`;
const side=(a,b)=>`<div class="twins">${a}${b}</div>`;
const legend=items=>`<div class="legend">${items.map(([c,t])=>`<span><i class="sw ${c}"></i>${t}</span>`).join('')}</div>`;
const fig=(a,b,content,keys,cap)=>`<figure><div class="head">${a}<span class="tag">${b}</span></div><div class="chart">${content}</div>${legend(keys)}<figcaption>${cap}</figcaption></figure>`;
const table=(head,rows,on=-1)=>`<table><thead><tr>${head.map(k=>'<th>'+k+'</th>').join('')}</tr></thead><tbody>${rows.map((row,j)=>'<tr class="'+(j===on?'on':'')+'">'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}</tbody></table>`;
function slider(key,label,value,a,b,d=1){
  return `<div class="field"><div class="row"><label for="f-${key}">${label}</label><output for="f-${key}">${value}</output></div><input type="range" data-key="${key}" id="f-${key}" min="${a}" max="${b}" step="${d}" value="${S[key]}" aria-valuetext="${value}"></div>`;
}
function choose(key,label,values){
  return `<div class="field"><label for="f-${key}">${label}</label><select data-key="${key}" id="f-${key}">${values.map(([v,t])=>`<option value="${v}" ${v===S[key]?'selected':''}>${t}</option>`).join('')}</select></div>`;
}
function flags(key,label,values){
  return `<div class="field"><div class="row"><span>${label}</span></div><div class="segments" role="group" aria-label="${label}">${values.map(([v,t])=>`<button id="b-${key}-${v}" data-key="${key}" data-value="${v}" aria-pressed="${v===S[key]}">${t}</button>`).join('')}</div></div>`;
}
function buttons(items){
  return `<div class="pair tight">${items.map(([id,t])=>`<button data-action="${id}" id="a-${id}">${t}</button>`).join('')}</div>`;
}
function routeFields(){
  return flags('route','Transport path',[['kag','Kagome · 99'],['tri','Triangle · 45']])+
   slider('step','Visit',S.step+' / '+(D.routes[S.route].length-1),0,D.routes[S.route].length-1)+buttons([['first','Start'],['prev','− 1'],['mark','Shared mark'],['next','+ 1'],['last','End']]);
}
actions.first=()=>S.step=0;
actions.prev=()=>S.step=max(0,S.step-1);
actions.mark=()=>S.step=(S.route==='tri'?10:22);
actions.next=()=>S.step=min(D.routes[S.route].length-1,S.step+1);
actions.last=()=>S.step=D.routes[S.route].length-1;
