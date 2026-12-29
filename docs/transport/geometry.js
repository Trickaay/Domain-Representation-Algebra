"use strict";
function matrixFocus(cell){
  const modals=D.traces.map(([l,m,row])=>[l,m,row.find(([c])=>c===cell)?.[1]||0]);
  const u=Math.floor(cell/9),v=cell%9;
  let g=txt(137,26,'Address (u, v)','major')+txt(405,26,'Degree ℓ, order m','major');
  for(let j of seq(9)){
    g+=txt(26,71+22*j,j)+txt(47+22*j,51,j)+txt(287,71+22*j,j);
    for(let k of seq(9)){
      const hit=9*j+k===cell;
      g+=rect(38+22*k,57+22*j,18,18,hit?gold:j-k===u-v?jade:'#46717a',3,hit?1:.75);
    }
  }
  for(let [l,m,c] of modals){
    const pt=[406+13*m,66+22*l];
    g+=dot(pt,c?3+4.5*abs(c):3.35,c?(c>0?jade:pink):'#5b828b',ink,.5);
    if(l===max(u,v)&&m===u-v)g+=dot(pt,9,'none',gold,1.4);
  }
  for(let m=-8;m<=8;m+=2)g+=txt(406+13*m,261,m,'little');
  g+=arrow([247,143],[272,143],gold)+txt(136,281,'Row '+u+' · column '+v)+txt(405,281,'Order '+pm(u-v,0));
  return svg(540,293,g,'A highlighted address and its distribution over signed angular harmonics');
}
function capsChart(l,m){
  const P=camera(143,128,10.1,.58,.44);
  let dots=[],drawing='',shadow='';
  for(let side of [1,-1]){
    for(let face of seq(4))for(let i=0;i<=8;i++)for(let j=-i;j<=i;j++){
      let x=side*j,y=i;
      for(let d=0;d<face;d++)[x,y]=[y,-x];
      const a=P([x,y,side*(8-i)]),hit=i===l&&j===m;
      const paint=side>0?jade:pink;
      dots.push([a[2],dot(a,hit?4.7:1.95,hit?gold:paint,ink,.4,hit?1:.67),hit]);
    }
  }
  for(let hi of [false,true])for(let p of dots.sort((a,b)=>a[0]-b[0]))if(p[2]===hi)drawing+=p[1];
  for(let i=-8;i<=8;i++)for(let j=-8;j<=8;j++){
    const a=max(abs(i),abs(j)),b=min(abs(i),abs(j)),selected=l===a&&abs(m)===b;
    shadow+=dot([387+10*i,128+10*j],selected?4.2:2.6,selected?gold:a===b||a===8?lilac:grid,ink,.5);
  }
  drawing+=txt(142,247,'514 glued sites','major')+txt(386,247,'289 planar sites','major');
  return svg(522,265,drawing+shadow,'Two glued square pyramids and the overlaps in their planar projection');
}
pages.harmonics=()=>{
  const u=Math.floor(S.cell/9),v=S.cell%9,m=u-v,seqs=seq(9).map(x=>[x,String(x)]);
  const hits=D.traces.flatMap(([l,k,row])=>row.filter(([c])=>c===S.cell).map(([c,a])=>[l,k,a]));
  const focus=pathState().visit,ord=S.cell===9*focus.row+focus.column;
  const viz=fig('Trace harmonics','L = 8',matrixFocus(S.cell),[['g','Address label'],['','Positive'],['p','Negative']],
    'The amber circle marks the storage slot. The coloured dots give the actual expansion of a unit input in the normalized grid. Dot size follows coefficient magnitude.');
  return layout(viz,title('Choose one matrix cell')+
    side(choose('u','Row u',seqs),choose('v','Column v',seqs))+
    buttons([['centre','Centre'],['corner','(8, 0)'],['visit','Use path cell']])+
    buttons([['toDomains','Compare this order across all three charts ↗']])+
    stats([['Degree label',max(u,v)],['Order m',pm(m,0)],['Active',hits.length]])+
    note(hits.length===1?'One pure degree':'Multiple degrees share this order',
      (ord?'Following the selected path address. ':'')+'The order stays fixed because every contributing entry lies on the same signed diagonal. Clock station '+mod(m,9)+' alone cannot separate all signed orders.')+
    small('Compare the centre with (8, 0). The centre excites degrees 0, 2, 4, 6 and 8. At the extreme order there is only one degree.'))+
    halves(panel(title('Coefficient weights','Unit cell in the trace metric')+
      table(['Degree','Order','Coefficient','Power'],hits.map(([l,m,a])=>[l,pm(m,0),pm(a,4),fmt(100*a*a,2)+'%']))+
      small('The squared coefficients sum to '+fmt(sum(hits.map(t=>t[2]**2)),5)+'. The signs are part of the basis convention.')),
      panel(title('What separates the layers?','Three geometries + a remainder')+
      table(['Independent readings added','Rank of 324'],['Two routes and a baseline','Second axis','Separate flat reference','Two constant-mode references'].map((name,i)=>[name,D.layers[i]]))+
      small('The baseline combines spherical, flat, hyperbolic and residual channels. Flat and residual receive the same phase. Subtracting the predicted sum from a measured wave defines a residual without adding a new observation.')))+
    halves(fig('Eight triangular faces','Dual cube',capsChart(max(u,v),m),[['','Top cap'],['p','Bottom cap'],['g','Selected labels']],
      'Each face contains 81 labels. The two fans can share an equator. Gluing identifies boundary addresses, while projection also merges interiors.'),
      panel(title('What the square forgets','648 face labels')+
      table(['Multiplicity','Sites','Labels'],[['1',392,392],['2',116,232],['4',6,24]])+
      small('The six four-way contacts are the two tips and four equatorial corners. These positions describe a layout. A choice of curvature and a rule for moving directions along the faces are still needed.')+
      note('Test the geometry separately','A pyramid fitted to a single loop matched only that loop and its reverse among 56 oriented triangles. Try the two triangles together in the next geometry test.')));
};
actions.toDomains=()=>{S.mode9=Math.floor(S.cell/9)-S.cell%9;location.hash='domains'};
actions.centre=()=>S.cell=40;
actions.corner=()=>S.cell=72;
actions.visit=()=>{const v=pathState().visit;S.cell=v.row*9+v.column};
function height(r){return S.side*3/(3+r*r)}
function surf(r){
  const P=camera(256,103,78,-.36,.416), H=height;
  let a='';
  const circ=(d,z)=>pts(92,x=>P([...xy(T*x,d),z]));
  for(let j of seq(32)){
    a+=path(pts(40,t=>P([...xy(j*T/32,t*2.53),H(t*2.53)])),grid,.9,.79);
  }
  for(let j of seq(16)){let d=(j+1)*2.53/16;a+=path(circ(d,H(d)),d<1?jade:pink,.75,.59)}
  a+=path(circ(1,H(1)),gold,2.1)+path(circ(r,H(r)),chalk,1.3,.93,'none','3 3')+path(circ(2.53,0),grid,1,.81,'3 4');
  const mark=(d,h)=>P([...xy(.83,d),h]);
  a+=arrow(mark(r,0),mark(r,H(r)),chalk,2)+dot(mark(r,H(r)),5.4,gold);
  const pt=(x,y)=>[256+86*x,308-56*y];
  a+=txt(256,232,'SECTION THROUGH THE CENTRE','little')+line(pt(-2.5,0),pt(2.5,0),grid,1.3,'4 4')+txt(26,312,'0');
  for(let [x,y,col] of [[-2.5,-1,pink],[-1,1,jade],[1,2.5,pink]])a+=path(pts(50,t=>{let r=x+t*(y-x);return pt(r,H(r))}),col,2.5);
  for(let i of [-1,1])a+=dot(pt(i,H(i)),4.3,gold);
  a+=arrow(pt(r,0),pt(r,H(r)),chalk)+dot(pt(r,H(r)),5.6,gold);
  return svg(512,386,a,'Radial surface with the transition ring and signed height at the selected location');
}
function gains(w){
  return D.radial.map(([n,p],l)=>sqrt(n*max(0,1-w*w)**l)*sum(Object.entries(p).map(([k,a])=>a*w**Number(k))));
}
function bars(a,j){
  const scale=max(...a.map(abs),.2);
  let art=line([206,16],[206,231],grid);
  for(let k of seq(9)){
    const x=142*a[k]/scale,y=19+24*k;
    if(k===j)art+=rect(5,y-11,411,23,grid,4,.3);
    art+=txt(17,y+4,'ℓ'+k,'','start')+rect(min(206,206+x),y-5,abs(x),10,a[k]<0?pink:jade,2)+txt(411,y+4,pm(a[k]),abs(a[k])<1e-10?'g':'','end');
  }
  return svg(425,235,art,'Signed radial multiplier by harmonic degree, from zero to eight');
}
pages.levels=()=>{
  const r=S.radius/20,h=height(r),sl=-6*S.side*r/(3+r*r)**2, K=108*(1-r*r)/((3+r*r)**5*(1+sl*sl)**2);
  const w=S.profile===0?h:S.profile===1?0:S.profile===2?.25:.5, a=gains(w),rank=[D.shelves[S.radius],45,68,80][S.profile];
  const missing=a.flatMap((x,l)=>abs(x)<1e-10?[l]:[]);
  return layout(fig('A radial surface',S.side>0?'Bump · h > 0':'Dip · h < 0',surf(r),[['','K > 0'],['g','K = 0'],['p','K < 0']],
    'The white arrow measures signed height above the zero plane. The amber ring marks the change in Gaussian curvature. The upper mesh is a perspective drawing.'),
    flags('side','Vertical displacement',[[-1,'↓ Pull down'],[1,'↑ Push up']])+
    slider('radius','Distance from the centre',fmt(r,2),0,50)+buttons([['origin','Centre'],['rim','Changeover'],['beyond','Outer rim']])+
    stats([['Height h',pm(h,4)],['Slope',pm(sl,4)],['Curvature K',pm(K,4)]])+
    note(K===0?'Transition ring':K>0?'Both bends have the same sign':'The bends have opposite signs',
      (K===0?'Only the radial bend vanishes. ':'')+'Reversing the height flips the slope and keeps K unchanged.')+
    choose('profile','Set the fourth coordinate w',[[0,'Use the selected height h'],[1,'Flat section · 0'],[2,'Check a node · ¼'],[3,'Check a node · ½']])+
    slider('ell','Harmonic degree ℓ',S.ell,0,8)+stats([['Depth w',pm(w,3)],['Multiplier',pm(a[S.ell],3)],['Rank',rank+' / 81']]))+
    halves(fig('Depth multiplier','Before iℓ phase',bars(a,S.ell),[['','Positive'],['p','Negative']],
      'The real multiplier changes sign on odd degrees when w reverses. The bars rescale with the largest magnitude. At a node all orders of the same degree vanish.'),
      panel(title('Where to measure','51 radial settings')+
      note(missing.length?'Missing degrees · '+missing.join(', '):'All degree factors survive',
        'Rank here assumes complete angular sampling at one depth. A small nonzero multiplier still makes inversion sensitive to error.',!!missing.length)+
      table(['Criterion','Radius'],[['Largest minimum squared gain','1.85'],['Two equal exposures','1.60, 2.45']])+
      small('Only the first option uses the selected height as depth. This is a testable modelling choice. The profile alone does not supply a fourth-coordinate sensor.')+
      buttons([['best','Best single level'],['paired','Cycle the pair']])))+
    halves(panel(title('The three cube turns','Ternary settings')+table(['Turns scanned','Rank'],[['First',35],['First and second',69],['All three',81],['All three, depth erased',39]])+
      small('The spatial turn preserves the depth coordinate. Locking the turn to the ternary height leaves rank 66. Fifteen independent additional settings recover the missing directions.')),
      panel(title('Reflection and phase','Two different reversals')+eq('w ↦ −w gives (−1)ℓ · radial factor')+
      small('A half wavelength instead reverses every component of (F, R). Degree eight is even under that full inversion. The sign survives in the raw wave when a coherent reference is available.')+
      small('The real multiplier displayed here is N₈ℓ (1−w²)^(ℓ/2) C₈₋ℓ^(ℓ+1)(w), with the common basis factor i raised to ℓ kept separate.')));
};
for(let [key,r] of [['origin',0],['rim',20],['beyond',30],['best',37]])actions[key]=()=>Object.assign(S,{profile:0,radius:r});
actions.paired=()=>Object.assign(S,{profile:0,radius:S.radius===32?49:32});

function curved(r,t,k){
  const h=1+k*r*r;
  return [...xy(t,2*r/h),(1-k*r*r)/h];
}
function triangleChart(k,a){
  const shapes=[[0,3,6,0],[0,1,3,0]],view=S.projection;
  const h=k>0?86:64,P=camera(224,k>0?154:170,h,-.57,.34);
  const screen=([x,y,z])=>view?[224-156*y/(1+z),155-156*x/(1+z)]:P([x,y,z]);
  let draw='';
  if(!view){
    const pole=P([0,0,-1]),end=k===1?.95:.535;
    draw+=line(pole,P([0,0,1.96]),grid,1,'3 3')+dot(pole,3,chalk)+txt(pole[0]-10,pole[1]+7,'−1','little','end');
    draw+=path(pts(90,t=>P([...xy(T*t,.82),0])),sky,1.2,.69,'#205767');
    for(let j of seq(9))draw+=path(pts(72,t=>P(curved(end*(1+j)/9,T*t,k))),grid,.7,.65);
    for(let j of seq(20))draw+=path(pts(40,t=>P(curved(t*end,T*j/20,k))),grid,.7,.68);
    for(let j of [0,1,3,6]){
      const pt=curved(a,T*j/9,k);
      draw+=line(pole,P(pt),sky,.9,'4 4',.73)+dot(P([...xy(T*j/9,a),0]),3,sky);
    }
    draw+=txt(40,23,k>0?'S²':'H²','major','start')+txt(410,276,'Projection from −1','little','end');
  }else{
    for(let r of [.2,.4,.6,.8])draw+=dot([224,155],156*r,'none',grid,.8,.5);
    for(let i=0;i<9;i++)draw+=line([224,155],xy(-T*i/9-PI/2,126,224,155),grid,.8,'4 5');
    draw+=txt(19,22,k>0?'S²':'H²','major','start')+txt(420,277,'Disc view','little','end');
  }
  const base=seq(9).map(j=>curved(a,T*j/9,k));
  for(let [idx,points] of shapes.entries()){
    if(S.shape!=='both' && S.shape!==String(idx))continue;
    for(let j of seq(3)){
      const u=base[points[j]],v=base[points[j+1]];
      const geo=pts(64,t=>{
        const q=tween(u,v,t),s=sqrt(k*(q[0]**2+q[1]**2)+q[2]**2);
        return screen(mul(q,1/s));
      });
      draw+=path(geo,idx===0?gold:jade,2.5,.94);
    }
  }
  for(let j of seq(9)){
    const pos=screen(base[j]);
    draw+=dot(pos,[0,1,3,6].includes(j)?4.8:2.9,chalk);
    const center=screen([0,0,base[j][2]]),dir=sub(pos,center);
    if(view || [0,1,3,6].includes(j)){
      const label=zadd(pos,mul(dir,17/max(1,norm(dir))));
      draw+=txt(label[0],label[1]+4,j);
    }
  }
  return svg(448,290,draw,k>0?'Geodesic triangles on a spherical cap':'Geodesic triangles on the upper hyperboloid');
}
function gaps(plus,minus){
  const types=[[0,0]];
  for(let k of [1,-1])for(let i=-8;i<=8;i++)if(i)types.push([k,i]);
  const selected=seq(2).filter(i=>S.shape==='both'||S.shape===String(i));
  let best=1,pair;
  for(let i of seq(33))for(let j of seq(i)){
    const angles=([k,m],u)=>m*(k===1?plus[u]:minus[u]);
    const gap=max(...selected.map(u=>abs(wrap(angles(types[i],u)-angles(types[j],u)))));
    if(gap<best){best=gap;pair=[types[j],types[i]]}
  }
  const show=([k,m])=>k===0?'unchanged':(k>0?'S²':'H²')+' m='+pm(m,0);
  return {degrees:best*360,name:pair.map(show).join(' and ')};
}
pages.triangle=()=>{
  const a=.45,b=S.rad===45?.45:9/sqrt(319),tri=[[0,3,6,0],[0,1,3,0]];
  const plus=tri.map(t=>turn(t,1,a)),minus=tri.map(t=>turn(t,-1,b)),gap=gaps(plus,minus);
  const chart=(k,r,phase)=>fig(k>0?'+9 · Sphere':'−9 · Hyperbolic','ρ = '+fmt(r,4),triangleChart(k,r),
       [['g','0 → 3 → 6 → 0'],['','0 → 1 → 3 → 0']],
       (k>0?'ρ = tan(r/2)':'ρ = tanh(r/2)')+'. At order '+S.order+', the two returns are '+deg(S.order*phase[0])+' and '+deg(S.order*phase[1])+'.');
  return halves(chart(1,a,plus),chart(-1,b,minus))+
    halves(panel(flags('projection','View',[[0,'Lifted surface'],[1,'Projected disc']])+
    flags('shape','Use in the separation test',[['0','0–3–6'],['1','0–1–3'],['both','Both']])+
    flags('rad','Hyperbolic chart radius',[[45,'Same radius'],[50,'Match first loop']])+
    slider('order','Order for the two return angles',pm(S.order,0),-8,8)+
    stats([['Closest gap',fmt(gap.degrees,3)+'°'],['Label count','33']])+
    small('Closest pair across all orders from −8 to 8, including one unchanged class — '+gap.name+'. The gap uses the larger wrapped separation across the selected loops.')),
    panel(title('Do the two curvatures cancel?','Signed return · one unit of order')+
      table(['Loop','+9','−9','Sum'],tri.map((t,j)=>[t.slice(0,3).join('–'),deg(plus[j]),deg(minus[j]),deg(plus[j]+minus[j])]))+
      note(S.rad===45?'The second triangle separates close labels':'A fit on one loop fails on the next',
        S.rad===45?'At equal radius, 0–3–6 alone leaves a 1.609° closest gap. Combining both loops raises it to 11.958°. The flat layer and every zero-order mode still return unchanged.':'Choosing 9/√319 as the hyperbolic radius cancels the 0–3–6 return. A different triangle still misses by 17.56°. Mirroring the drawing cannot enforce opposite transport.',S.rad!==45)+
      small('The Euclidean label 9 gives zero return angle. <a href="#domains">Test which triangle can identify the layer →</a>')+
      small('The meridian lines use central projection from the height −1. Changing the drawing preserves the transported angles.')))+
    halves(panel(title('Distinguishing mixtures','Equal radius only')+
      table(['Sequence design','Shots','κ₂'],[['Both loops · length ≤ 4',41,fmt(D.contrast[0].condition,2)],['Four loops · length ≤ 2',41,exp(D.contrast[1].condition)],['0–1–3 repeated',33,fmt(D.contrast[2].condition,0)]])+
      small('These are separate coherent readings of concatenated loops and their reverses. A pair of angles can identify one label. Arbitrary mixtures of 33 labels require a matrix with at least 33 independent rows.')),
      panel(title('Why the apex alone fails','One fitted pyramid per sign')+
        table(['Route','Apex +','Chart +','Apex −','Chart −'],['tri','kag'].map(key=>[key==='tri'?'Triangle':'Kagome',...[1,-1].flatMap(k=>D.caps[k].predictions[key].slice(1).map(a=>pm(a,1)+'°'))]))+
        small('Both walks wind once in the negative direction. The fitted tip gives them the same result. Carrying the direction along the actual edges distinguishes them.')))+
    details('How the angles are calculated',eq('g = ∏ (1 + κρ² exp(iΔθ)) / (1 + κρ² exp(−iΔθ))')+
    'Each factor uses the directed step Δθ on the nine-position clock. The curve between two lifted points is found by normalizing their positive interpolation with the sphere or hyperboloid metric. The return of an order m is g raised to m. The view is an illustration of parallel transport on this chart.');
};
