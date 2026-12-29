"use strict";
function paired(key,edited){
  const rows=D.routes[key],start=rows[0];
  return rows.map(({liftX,liftY},i)=>{
    const x=(liftX-start.liftX)/18,y=(liftY-start.liftY)/18;
    const v=(2*x+3*y)/13+(edited&&i===4?1/234:0);
    return {a:[x,y],b:[x-y+v,v]};
  });
}
function fibrePlot(rec,pos,yaw,show){
  // The standard embedded drawing of the two phase circles. The diagonal
  // curves (x+t,y+t) are the fibres. Physical amplitude is kept separate.
  const P=camera(194,154,112,yaw,.52);
  const tor=([x,y])=>P([ ...xy(T*x,1.12+.47*cos(T*y)),.47*sin(T*y)]);
  const segments=[];
  function add(a,b,c,w,opacity,order=0){
    segments.push([(a[2]+b[2])/2+order,()=>line(a,b,c,w,'',opacity)]);
  }
  for(let j=0;j<24;j++){
    const fn=t=>tor([j/24,t]);
    for(let i=0;i<36;i++)add(fn(i/36),fn((i+1)/36),grid,.72,.46);
  }
  for(let j=0;j<12;j++){
    const fn=t=>tor([t,j/12]);
    for(let i=0;i<80;i++)add(fn(i/80),fn((i+1)/80),grid,.72,.48);
  }
  const at=rec[pos], f=t=>tor([at.a[0]+t,at.a[1]+t]);
  for(let i=0;i<128;i++)add(f(i/128),f((i+1)/128),lilac,1.9,.9,.03);
  for(let id of (show===0?['a','b']:show===1?['a']:['b'])){
    for(let k=0;k<rec.length-1;k++){
      const A=rec[k][id],B=rec[k+1][id], n=10;
      const points=pts(n,t=>tor(tween(A,B,t)));
      for(let j=0;j<n;j++){
        const a=points[j], b=points[j+1],depth=(a[2]+b[2])/2;
        const alpha=(depth>0?.98:.72)*(k<pos?1:.45);
        segments.push([depth-.18,()=>path([a,b],ink,4.7,alpha*.77)]);
        segments.push([depth+.012,()=>path([a,b],id==='a'?jade:gold,2.6,alpha)]);
      }
    }
  }
  let out=segments.sort((a,b)=>a[0]-b[0]).map(k=>k[1]()).join('');
  const a=tor(at.a),b=tor(at.b);
  if(show!==2)out+=dot(a,6,jade,chalk,1.3);
  if(show!==1)out+=dot(b,8,'none',gold,2.3)+dot(b,3.8,gold);
  return svg(388,306,out,'Two closed walks on a phase torus and the common phase circle at the chosen visit');
}
function fibreClock(a,b){
  const r=86, ax=115,ay=118,P=camera(ax,ay,r,1.05,.36);
  let data=sphere(P,r)+mesh(P,-.04,sky,.9);
  const A=spherePoint(mul(phase(a[1]),sqrt(.48)),mul(phase(a[0]-.25),sqrt(.52)));
  const B=spherePoint(mul(phase(b[1]),sqrt(.48)),mul(phase(b[0]-.25),sqrt(.52)));
  data+=line(P([0,0,-1.15]),P([0,0,1.15]),grid,1,'4 4')+line([ax,ay],P(A),chalk,1.3)+dot(P(A),5,jade)+dot(P(B),8,'none',gold,2);
  data+=txt(ax,237,'One sphere point','major')+txt(ax,258,'Z = −0.04');
  data+=dot([313,121],64,'none',grid,1.2);
  for(let j=0;j<18;j++)data+=line(xy(T*j/18,61,313,121),xy(T*j/18,67,313,121));
  for(let [v,col,w] of [[a,jade,3.5],[b,gold,2]]){
    const pt=xy(-T*v[1]-PI/2,59,313,121);
    data+=arrow([313,121],pt,col,w);
  }
  data+=dot([313,121],4,chalk)+txt(313,42,'0')+txt(313,215,'F phase')+txt(313,239,deg(b[1]-a[1]),'g major')+txt(313,260,'difference');
  return svg(410,282,data,'Both Smith vectors and the two forward phases relative to the launch');
}
function track(rec,i){
  const P=([x,y])=>[54+139*x,220-62*y];
  let marks='';
  for(let j=0;j<=3;j++){
    marks+=line(P([0,j]),P([2,j]),grid)+txt(15,225-62*j,j);
    if(j<3)marks+=line(P([j,0]),P([j,3]),grid)+txt(54+139*j,240,j);
  }
  marks+=txt(37,20,'Forward Y / 18','','start')+txt(330,260,'Return X / 18','','end');
  for(let [k,c] of [['a',jade],['b',gold]]){
    marks+=path(rec.map(d=>P(d[k])),c,1.5,.42)+path(rec.slice(0,i+1).map(d=>P(d[k])),c,2.7)+dot(P(rec[i][k]),5,c);
  }
  marks+=line(P(rec[i].a),P(rec[i].b),lilac,1.3,'4 3');
  return svg(363,271,marks,'Unwrapped return phase against forward phase, in turns');
}
pages.fibres=()=>{
  const key=S.route,kag=key==='kag',edited=kag&&S.other==='edited',i=S.step;
  const rec=paired(key,edited),{a,b}=rec[i],v=D.torus[key];
  const rank=kag?D.counts.rivals[+edited]:v.gauge_rival;
  const diff=b[1]-a[1],dist=2*abs(sin(PI*diff));
  let content=layout(fig('Two phase circles','48 / 52 power',fibrePlot(rec,i,S.yaw*T/360,S.coarse),
    [['','Saved lift · (2, 3)'],['g','Rival · (0, 1)'],['l','Fibre at this visit']],
    'The purple circle changes both phases together. Every point along it maps to one Smith vector. Outlined dots mark the selected visit.'),
    routeFields()+flags('coarse','Show on the torus',[[0,'Both'],[1,'Saved lift'],[2,'Rival']])+
    (kag?flags('other','Rival phase schedule',[['base','Original'],['edited','Shift visit 4']])+buttons([['edit','Inspect visit 4 · +1/234 turn']]):'')+
    slider('yaw','Rotate the view',S.yaw+'°',0,360,2)+
    stats([['Sphere gap','0'],['Fibre shift',deg(diff)],['Spinor gap',fmt(dist)]])+
    note(dist<1e-8?'The two lifts meet here':'Same sphere, different phases',
      dist<1e-8?'Use the shared mark to compare an interior visit. The start and end alone hide the route.':'At this visit a coherent phase reference distinguishes the paths. The sphere measures only the difference between the two branch phases.'));
  content+=halves(fig('The projection','Smith sphere',fibreClock(a,b),[['','Saved'],['g','Rival']],
    'The ring and dot on the sphere coincide. The hands at right measure the forward phase from a common launch.'),
    fig('The lift','Turns since launch',track(rec,i),[['','Saved'],['g','Rival']],
    'A diagonal shift leaves X − Y unchanged. Both paths make one negative relative turn. The path and the fibre over a point are different curves.'));
  content+=windingDisplay(rec,key,edited);
  content+=halves(panel(title('Which readings survive?','Degree eight · 81 complex modes')+
    table(['Data kept','Rank','Missing'],[['Lifted visit phases',v.rank[0],81-v.rank[0]],['Phases modulo 18',v.rank[3],81-v.rank[3]],
      ['Grid without parity',v.rank[1],81-v.rank[1]],['Clock alone',v.rank[2],81-v.rank[2]],['Rival phases',rank,81-rank]],4)+
    small('The table compares complete routes at the fixed 48/52 split. A second traversal in reverse gives the same rows in reverse order.')),
    panel(title(kag?'One small phase change':'The shorter route','Reconstruction')+
    (kag?stats([['Saved κ₂',fmt(v.condition,2)],['Rival κ₂',edited?exp(v.edited_condition):'∞'],['Rank',rank+' / 81']])+
      note(edited?'Full rank, high sensitivity':'One invisible combination',edited?'Moving both phases at one visit by 1/234 turn restores rank 81. Both rivals remain unknots. The larger condition number means some errors can be amplified much more.':'The rival has just eight distinct return phases for nine columns that depend only on that phase. Toggle the shift to break the tie.',true)+
      small('On the saved lift, omitting offsets 0 and 1 in every 11-step block leaves 81 readings. Predicting 18 withheld readings in 16 synthetic fields had maximum error '+exp(v.held)+'.'):
      small('The Triangle has only 45 distinct starting visits. Even with both phases, one traversal cannot supply 81 independent samples. Switch to Kagome for the one-visit test.'))));
  return content+details('Coordinates, winding and the limits of the comparison',
    eq('F = √p exp(2πiY/18) · R = −i√(1−p) exp(2πiX/18)')+
    'Subtract the starting lift from each saved address. Compare it with Y′ = (2X + 3Y)/13 and X′ = Y′ + X − Y. The optional adjustment adds 1/13 to both primed coordinates at visit 4. In this drawing each fixed power split gives a torus in the unit three-sphere. Its equal-phase circles are Hopf fibres. The display uses a standard ring torus for those angles. A torus alone does not imply a knot.'+
    small('Wrapped phases retain the sample values for the integer Fourier modes. Determining the winding of an arbitrary path between visits requires a continuity and step-size assumption. Here the paths use the declared piecewise linear lifts. The full counts here refer to the two lifted branches. The Sign clock shows a separate contour count beside the three geometry labels.'));
};
actions.edit=()=>S.step=4;

function pathState(){
  const all=D.routes[S.route].slice();
  if(S.reverse)all.reverse();
  const seq=all.slice(0,S.step+1),visit=seq.at(-1),m=S.follow?visit.signedDiagonal:S.selected;
  const g=turn(seq.map(v=>v.phaseClass),S.layer,chartRadius9(S.layer));
  return {all,seq,visit,m,g};
}
function lineWave(A,B,phi){
  const P=(t,a)=>[20+480*t,102-47*a];
  let o='';
  for(let j of [-1,0,1])o+=line(P(0,j),P(1,j),grid,1,j?'3 4':'');
  const fn=t=>[zadd(mul(phase(t*phi),A),mul(phase(B[0]-t*phi),B[1]))].flat();
  for(let j of [1,-1,0])o+=path(pts(200,t=>P(t,j?j*norm(fn(t)):fn(t)[0])),j?grid:jade,j?1.5:2.6,1,'none',j?'4 4':'');
  for(let k of [0,1]){
    o+=line(P(k,-1.54),P(k,1.54),sky,1.2)+dot(P(k,fn(k)[0]),5,k?gold:jade)+txt(P(k,0)[0],20,'P'+(k+1),'major');
  }
  o+=txt(260,19,fmt(phi,4)+' turns between pickups');
  return svg(520,189,o,'Real field at the reference time and both amplitude envelopes');
}
function tesseract(q,qp,yaw){
  const ca=cos(yaw),sa=sin(yaw),rot=([x,y,z,w])=>[x*ca-z*sa,y,z*ca+x*sa,w];
  const project=([x,y,z,w])=>{
    const d=1/(3.4-w);
    return [137+106*d*(x+.69*z+.14*w),116+112*d*(-y+.50*z+.17*w)];
  };
  const corners=seq(16).map(j=>seq(4).map(k=>((j>>k)&1)?1:-1));
  const draw=v=>project(rot(v));
  const verts=corners.map(draw);
  let out='';
  for(let k=0;k<4;k++)for(let j=0;j<16;j++)if(!((j>>k)&1))out+=line(verts[j],verts[j|(1<<k)],k===3?sky:grid,1.1,'',k===3?.6:.91);
  for(let p of verts)out+=dot(p,2.1,sky,ink,.6);
  out+=arrow(draw([0,0,0,0]),draw(q),gold)+path([draw(q),draw(qp)],lilac,1.7)+dot(draw(q),4.7,gold)+dot(draw(qp),7,'none',lilac,2.6);
  return out;
}
function waveChart(a,b,q,qp,uf,g,rot){
  const P=camera(131,122,87,rot,.39);
  let s=sphere(P,87)+mesh(P,a[2],sky,.9);
  s+=path(pts(96,t=>P([...xy(T*(uf-2*t*g),hypot(a[0],a[1])),a[2]])),jade,2.6)+line(P([0,0,0]),P(a),gold,1.8)+dot(P(a),5,gold)+dot(P(b),8,'none',lilac,2.6);
  s+=' <g transform="translate(244 0)">'+tesseract(q,qp,rot)+'</g>';
  s+=txt(128,240,'Smith sphere','major')+txt(382,240,'4D box','major');
  return svg(520,251,s,'Smith vector and projection of the four real branch components into a tesseract');
}
const layerControl=()=>flags('layer','Geometry · register 9',[[-1,'−9  Hyperbolic'],[0,'9  Euclidean'],[1,'+9  Spherical']]);
function waveData(){
  const {seq,visit,m,g}=pathState(),p=S.balance/100,phi=S.drive*S.gap*11/8+S.hand/4,delta=S.offset/360;
  const f=mul(phase(phi),sqrt(p)),r=mul(phase(delta-phi),sqrt(1-p)),rp=mul(phase(delta-phi+g*m),sqrt(1-p));
  return {seq,visit,m,g,p,phi,delta,f,r,rp,q:f.concat(r),qp:f.concat(rp),a:spherePoint(f,r),b:spherePoint(f,rp)};
}
pages.paths=()=>{
  const {visit,m,g,p,phi,delta,q,qp,a,b}=waveData();
  const mono=S.medium==='sound',dist=mono?343:550,unit=mono?' mm':' nm',freq=mono?fmt(1000*S.drive,0)+' Hz':fmt(545.07719636*S.drive,2)+' THz';
  const wave=p===.5?'Standing':(p===0||p===1)?'Travelling':'Mixed';
  const graphic=fig('The same two branches',wave,lineWave(sqrt(p),[delta,sqrt(1-p)],phi)+waveChart(a,b,q,qp,delta,phi,S.yaw*T/360),
    [['','Field at P₁ and along the gap'],['g','Raw P₂'],['l','Transported']],
    'The upper trace is a real snapshot. Dashes outline its envelope. The lower views use coherent quadratures. Turn the camera to check projection overlaps.');
  const w=dist*8/(S.drive*11);
  let c=layout(graphic,flags('medium','Synthetic medium',[['sound','Sound'],['light','Light']])+
    slider('drive','Drive × reference',freq,.5,2,.01)+slider('gap','Base spacing',fmt(S.gap*dist,2)+unit,.001,.65,.0001)+
    buttons([['base','2/11 gap'],['split','Split 2/11'],['half','Half cycle gap']])+
    flags('hand','Additional displacement',[[0,'None'],[1,'+ ¼ λ'],[2,'+ ½ λ']])+
    slider('balance','Forward power',S.balance+'%',0,100)+slider('offset','Launch phase',S.offset+'°',-180,180)+
    stats([['Wavelength',fmt(w,2)+unit],['Total gap',fmt(phi*w,2)+unit],['Sphere Z',pm(a[2],2)]])+
    note('Read the phase independently',S.hand===2?'Both complex components reverse. Their product 2 F̅R and the Smith vector stay unchanged.':S.hand===1?'F gains a quarter turn and R loses one. Their relative azimuth moves by half a turn wherever both are present.':'Try the half and quarter steps. The geometry marker stays fixed. A mixed wave needs a signed reference to read the overall sign.'));
  c+=halves(panel(title('Carry the selected order','Clock & transport')+routeFields()+
      flags('reverse','Direction',[[0,'Forward'],[1,'Reverse']])+layerControl()+
      flags('follow','Harmonic order',[[1,'Follow cell'],[0,'Fixed order']])+(!S.follow?slider('selected','Signed order',pm(m,0),-8,8):'')+
      slider('yaw','Camera',S.yaw+'°',0,360,2)+buttons([['cell','Inspect this cell ↗'],['pathDomains','Compare this order in all three charts ↗']])),
    panel(title(visit.word+' · '+visit.state,'Address & phases')+
      stats([['Station',visit.phaseClass],['Order',pm(m,0)],['Transport',deg(m*g)]])+
      table(['Reading','Raw','Transport'],[
        ...q.map((x,i)=>[['Re F','Im F','Re R','Im R'][i],pm(x,4),pm(qp[i],4)]),
        ['Azimuth',p===0||p===1?'pole':deg(delta-2*phi),p===0||p===1?'pole':deg(delta-2*phi+g*m)],
        ['P₂ magnitude',fmt(hypot(q[0]+q[2],q[1]+q[3])),fmt(hypot(qp[0]+qp[2],qp[1]+qp[3]))]])+
      small('The route multiplies the return branch by gᵐ. Its cell address stays separate from the wave coordinates. Neither pole has a defined azimuth.')+
      small('Geometry '+tag9(S.layer)+' · chart radius '+fmt(chartRadius9(S.layer),4)+'. <a href="#domains">Compare all three on one triangle →</a>')+
      note('What the observer needs',abs(sin(T*phi))<1e-6?'At this spacing the two spatial equations coincide up to sign. Try a quarter wavelength.':'For the two signed pickups, the determinant has magnitude '+fmt(2*abs(sin(T*phi)))+'. A larger value makes the separation of the two travelling components less sensitive to noise.',abs(sin(T*phi))<1e-6)));
  return c+carryWave(q,m*g)+details('Calibration and phase references',eq('φ = 2π · (11/8 · drive · spacing + added turns)')+
    'The reference scales are 343 mm at 1 kHz and 550 nm at 545.07719636 THz. The synthetic propagation factor is 11/8. Splitting the gap doubles the drive and halves the spacing. Optical signs require a reference beam or another coherent measurement. Intensity alone cannot supply them.'+
    small('A coherent reference distinguishes opposite vectors. It cannot count arbitrary numbers of turns from an endpoint alone. The two branches have opposite propagation phases in this panel. A common phase is tested separately under Fibres.'));
};
actions.base=()=>Object.assign(S,{drive:1,gap:2/11,hand:0});
actions.split=()=>Object.assign(S,{drive:2,gap:1/11,hand:0});
actions.half=()=>Object.assign(S,{gap:4/(11*S.drive),hand:0});
actions.pathDomains=()=>{S.line9=1;S.mode9=pathState().m;location.hash='domains'};
actions.cell=()=>{const v=pathState().visit; S.cell=9*v.row+v.column;location.hash='harmonics'};

function windingDisplay(rec,key,edited){
  const model=D.unwind[key],saved=S.windLift==='saved';
  const desc=model.lifts[saved?'saved':edited?'edited':'graph'], chan=desc[S.charge];
  const d=S.charge, n=rec.length-1, period=n/9, field=saved?'a':'b';
  const marks=chan.asked,at=S.step,last=marks.at(-1);
  const X=t=>31+355*t/n, Y=y=>180-y*45;
  let a=txt(29,19,'Turns of F','','start');
  for(let k=0;k<=3;k++)a+=line([X(0),Y(k)],[X(n),Y(k)],grid,1)+txt(14,Y(k)+4,k);
  for(let i=0;i<=9;i++)a+=line([X(i*period),Y(0)],[X(i*period),Y(3)],grid,.7,'3 3')+txt(X(i*period),201,i*period,'little');
  a+=path(rec.map((q,j)=>[X(j),Y(q[field][1])]),sky,1.6)+line([X(at),33],[X(at),182],lilac,1.4,'4 3');
  for(let i of marks)a+=dot([X(i),Y(rec[i][field][1])],i%period===0?5:4,i%period===0?jade:gold);
  a+=dot([X(n),Y(chan.winding)],5,'none',jade,1.7)+txt(209,228,'Visits · repeated endpoint shown open');
  const extra=marks.length-9, w=chan.winding;
  return halves(fig('How often to read','Closed route',svg(414,245,a,'Forward phase truth with the initial and extra visits selected by the observer'),
    [['','Initial nine'],['g','Requested'],['b','Hidden path'],['l','Selected visit']],
    'Only the dots are supplied to the phase counter, wrapped into one turn. The blue curve shows the simulator’s answer for comparison. The Smith vector is available throughout.'),
    panel(title('Count the turns','Adaptive observer')+
      flags('windLift','Path to sample',[['saved','Saved lift'],['rival','Rival']])+
      flags('charge','Reference channel',[[1,'Signed F'],[2,'Squared F²']])+
      stats([['Readings',marks.length],['Extra',extra],['Turns (R, F)','('+(w-1)+', '+w+')']])+
      note(d===1?'The signs connect all nine marks':saved?'A naïve count gives the wrong sign':'Closure rules out extra turns',
        d===1?'The relative signs between marks suffice. A single flag applied to an entire path cannot replace them.':
        (saved?'Summing the shortest F² steps gives −3. A closed forward field must give an even count. ':'The starting marks alone cannot rule out a different winding. ')+
        'The observer splits ambiguous intervals until only one full count remains. It recovers '+(2*w)+' turns of F², hence '+w+' of F.',d===2&&saved)+
      small('This route assumes at most '+model.bound+' of a turn per step in F and at most 1/144 of a turn of phase error per reading before squaring. The first nine marks are required. Extra counts are minimal for these paths under those assumptions.')+
      details('Exact visit numbers and controls',eq(marks.join(' · '))+
        'The ten drawn verticals include the repeated endpoint. A separate fixed design for arbitrary allowed paths uses '+model.design.fixed+' signed visits. The noisy synthetic check passed all '+D.wind_trials.light.trials+' light and '+D.wind_trials.sound.trials+' sound trials across the study. Counting turns alone does not recover 81 unknown harmonic coefficients.')));
}
function carryWave(q,phaseShift){
  const rec=paired(S.route,S.route==='kag'&&S.other==='edited'),j=S.reverse?rec.length-1-S.step:S.step;
  const init=S.reverse?rec.length-1:0;
  function lift(k,t){
    const [x,y]=sub(rec[t][k],rec[init][k]);
    const rotate=([a,b],u)=>[a*cos(T*u)-b*sin(T*u),a*sin(T*u)+b*cos(T*u)];
    return rotate(q.slice(0,2),y).concat(rotate(q.slice(2),x+phaseShift));
  }
  const a=lift('a',j),b=lift('b',j),toSmith=v=>spherePoint(v.slice(0,2),v.slice(2));
  const smith=toSmith(a),degap=norm(sub(smith,toSmith(b)));
  const P=camera(111,113,84,S.yaw*T/360,.37);
  let o=sphere(P,84)+mesh(P,smith[2],sky)+dot(P(smith),5,jade)+dot(P(toSmith(b)),8,'none',gold,2);
  o+='<g transform="translate(200 0)">'+tesseract(a,b,S.yaw*T/360)+'</g>';
  o+=txt(109,229,'Shared sphere','major')+txt(338,229,'Both lifts','major');
  return halves(fig('Add the two phase schedules',S.medium,svg(466,249,o,'The transported launch through both rival phase schedules'),
    [['','Shared point'],['g','Saved vector'],['l','Rival vector']],
    'This extra test applies the route phases to the transported P₂ branches. It preserves the currently selected drive, spacing and power split.'),
    panel(title('Can you tell which route?','Same visit · same transport')+
      stats([['Smith gap',fmt(degap,6)],['Vector gap',fmt(norm(sub(a,b)),4)]])+
      table(['Component','Saved','Rival'],a.map((x,i)=>[['Re F','Im F','Re R','Im R'][i],pm(x,4),pm(b[i],4)]))+
      small('The relative phase advance is identical for both schedules. A shared launch reference can still reveal their common phase difference. The separate rank comparison in Fibres fixes the split at 48/52.')+
      '<a href="#fibres">Inspect the winding measurements →</a>'));
}
