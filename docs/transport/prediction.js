"use strict";
// This exercise is independent of the choice of single-order contrast.
// Work on the separated return branch at one temporal line. No tag,
// generator parameter or test observations are arguments of learnTurn9.
function learnTurn9(before,after){
  const [a,b,c,d]=[before,after].flatMap(row=>[extract9(row,6),extract9(row,7)]);
  if([a,b,c,d].some(v=>norm(v)<1e-7))return null;
  const q=divide9(multiply9(d,a),multiply9(b,c));
  return atan2(q[1],q[0])/T;
}
function predictTurns9(){
  const theta=turn(vertex9(),S.layer,chartRadius9(S.layer)),before=[],after=[];
  const A=sqrt(1-S.balance/100);
  const band=seq(17).map(i=>mul(phase(common9()+S.offset/360+(i-8)/17),A*(i===14||i===15?1:.08)));
  if(S.check9===1)band[14]=[0,0];
  band[5]=mul(band[14],-1);band[6]=mul(band[15],-1);
  for(const t of baseAngles9.concat(other9(7))){
    before.push(plus9(band.map((z,i)=>times9(z,(i-8)*t))));
    after.push(plus9(band.map((z,i)=>times9(z,(i-8)*(t+theta)+.19+
      (S.check9===2&&i===15?.2:0)))));
  }
  const est=S.arm?learnTurn9(before,after):null;
  const trials=[2,3,4].flatMap(n=>seq(17).map(i=>{
    const m=i-8, p=est===null?null:wrap(m*est);
    // Score against the withheld direction on each line only after fitting.
    const obs=wrap(m*(theta+(S.check9===3&&n===3?.5:0)));
    const err=p===null?null:norm(sub(phase(obs),phase(p)));
    return {n,m,p,obs,err};
  }));
  return {est,trials,hits:est===null?null:trials.filter(z=>z.err<1e-7).length};
}
function checkDiagram9(rows){
  let g=txt(248,20,'ANGULAR ORDER   m','little')+txt(18,53,'n','little');
  for(let i=0;i<17;i++){
    const x=49+i*26;
    if(i===8+S.mode9)g+=rect(x-12,30,24,201,'#2b535e',7);
    g+=txt(x,53,fmt(i-8,0),i===8+S.mode9?'g':'');
  }
  for(const n of [2,3,4]){
    const y=85+60*(n-2);
    g+=txt(18,y+6,n,n===S.line9?'g':'');
    for(const {m,p,obs,err} of rows.filter(q=>q.n===n)){
      const c=[49+26*(m+8),y],point=a=>xy(-T*a,9,...c);
      g+=dot(c,10,'none',grid,.9);
      if(p!==null){
        g+=line(c,point(p),chalk,2)+dot(point(obs),3.3,err<1e-7?jade:pink,ink,.6);
      }else g+=line([c[0]-5,y],[c[0]+5,y],grid);
    }
  }
  return svg(490,238,g,'Rotation of each signed angular order on temporal harmonics 2, 3 and 4. The line is the prediction and the point is the simulated return.');
}
function forecastPanel9(){
  const r=predictTurns9(), missing=r.est===null, saved=D.forecast9[S.medium];
  const why=!S.arm?'Turn on the coherent reference to read both complex phases.':
    S.balance===100?'The return branch is empty. Restore a mixed wave.':[
      'The two neighbouring orders recover the rotation, including its direction on the curved loops. The same multiplier predicts each temporal line.',
      'Order 6 is absent. Measuring the seventh power alone leaves seven possible unit rotations.',
      'The seventh order has an extra fifth of a turn during calibration. The observer interprets this as a change in geometry. Only multiples of five now agree.',
      'The third temporal line adds half a turn to the rotation. Its odd angular orders reverse. Even orders and both other lines still agree.'
    ][S.check9];
  return halves(fig('Predict a different frequency','Fixed 0, 1, 3 loop',checkDiagram9(r.trials),
    [['b','Prediction'],['','Agrees'],['p','Misses']],
    'Each small dial compares the predicted and actual unit multipliers. The highlighted column follows m above. This clean test uses orders 6 and 7 on the fundamental with seven extra angles, independently of the single-order menu.'),
    panel(title('Does the same rotation carry over?','Fit on n = 1 · check n = 2, 3, 4')+
      choose('check9','Calibration and test',[[0,'Shared rotation'],[1,'Missing order 6'],[2,'Gain drift on order 7'],[3,'Half turn on line 3']])+
      stats([['Pilot pair','6 and 7'],['Fitted turn',missing?'—':deg(r.est)],['Matches',missing?'—':r.hits+' / 51']])+
      note(missing?'Prediction withheld':r.hits===51?'All 51 rotations agree':'A discrepancy remains',why,missing||r.hits!==51)+
      small('A common phase of 0.19 turn cancels from the ratio (B₇ A₆) / (A₇ B₆). Only the two fundamental orders enter the fit. The dials compare phases for unit input coefficients.')+
      small('The separate noisy '+S.medium+' replay uses 17 incident sites for each withheld line. It checks '+saved.signed_returns.toLocaleString('en-US')+' complex returns and '+saved.withheld_pickups.toLocaleString('en-US')+' more pickup values. Largest return error '+fmt(saved.max_return_error,6)+' in model units.')));
}
