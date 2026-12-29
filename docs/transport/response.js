"use strict";
function responseChart(t,k,j){
  const ymax=1.13*max(...t.spectrum[k],...t.rows.map(r=>r.observed[k]));
  const X=i=>46+434*i/640,Y=y=>250-189*y/ymax;
  let o=txt(46,28,'Gain','','start')+txt(484,28,'Cycles / step','','end');
  for(let l=0;l<=4;l++){
    const v=l*ymax/4;
    o+=line([46,Y(v)],[480,Y(v)],grid,1,'',.65)+txt(38,Y(v)+4,fmt(v,2),'little','end');
  }
  for(let i=0;i<=640;i+=128)o+=txt(X(i),269,fmt(i/4096,3),'little');
  o+=path(t.spectrum[k].slice(0,81).map((v,i)=>[X(8*i),Y(v)]),jade,2.8);
  const x=X(t.maxima[k]);
  o+=line([x,49],[x,250],lilac,1.5,'5 4')+txt(max(x,46),43,fmt(t.maxima[k]/4096,4),'l',x<90?'start':'middle');
  for(let [i,row] of t.rows.entries()){
    const pos=[X(row.bin),Y(row.observed[k])];
    o+=dot(pos,4.7,gold)+(j===i?dot(pos,9,'none',chalk,1.4):'');
  }
  return svg(510,288,o,'Predicted finite-window frequency sweep and full nonlinear measurements');
}
function ringChart(t){
  const amp=t.ring.amplitudes,top=max(...amp);
  let a=txt(13,19,'Tangent amplitude · RMS','','start');
  for(let j of seq(4)){
    const h=105*amp[j]/top,x=27+96*j;
    a+=rect(x,164-h,62,h,sky,4,.9)+txt(x+31,155-h,fmt(amp[j]),'b')+txt(x+31,186,(12*j+1)+'–'+(12*j+12),'little');
  }
  a+=line([10,164],[400,164],grid)+txt(207,215,'Steps after release');
  return svg(410,225,a,'Four root mean square amplitudes after removing the drive');
}
pages.resonance=()=>{
  const t=D.trials[S.trial],k=S.component;
  const best=t.maxima[0],r=t.rows[S.point],fit=D.solve[t.start];
  const labels=D.trials.map((a,j)=>[j,'n = '+a.order+' · start '+a.start]);
  const r0=t.rows.find(d=>d.bin===best);
  return layout(fig('Co-rotating frame','36 × 36 lattice',responseChart(t,k,S.point),
      [['','Two-plane prediction'],['g','Full lattice'],['l','Predicted peak']],
      'The trace shows bins 0–640 from a 0–2048 sweep, drawn every eight bins. The full simulation tests selected frequencies. The white ring marks the reading at right.'),
    choose('trial','Spatial order and preparation step',labels)+
    flags('component','Pickup direction',[[0,'Tangent'],[1,'Axis W']])+
    choose('point','Tested drive frequency · cycles per step',t.rows.map((r,j)=>[j,fmt(r.bin/4096,5)+' · bin '+r.bin]))+
    stats([['Full lattice',fmt(r.observed[k],4)],['Two planes',fmt(r.predicted[k],4)],['One plane',fmt(r.one[k],4)]])+
    note(k===0?'Tangent response':'Axial response',t.order===1?'The tangent maximum lies at zero frequency for this long spatial wavelength. A maximum at zero does not establish an oscillatory resonance.':
      'The predicted '+(k===0?'tangent':'axial')+' maximum is at '+fmt(t.maxima[k]/4096,5)+' cycles per step. The release below always uses the tangent-optimal drive.')+
      small('The unforced uniform background turns at 0.11639 cycles per step. This rate exists even when the spatial vortex is absent.'))+
    halves(fig('After the drive stops','48 free steps',ringChart(t),[['b','Mean square root amplitude']],
      'A 96-step tangent-optimal drive precedes these four 12-step blocks. Read the decay separately from the frequency of the released motion.'),
      panel(title('Three different quantities','Temporal and spatial controls')+
      table(['Reading','Cycles / step'],[['Applied at tangent peak',fmt(best/4096,5)],['Free response',fmt(t.ring.peak_bin/4096,5)],['Uniform background',fmt(.1163873,5)]])+
      stats([['Late / first',fmt(t.ring.late_over_first,4)],['Peak gain',fmt(r0.observed[0],4)]])+
      small('A 4096-bin transform interpolates a short record. Nearby peak bins need not resolve two underlying physical frequencies.')))+
    halves(panel(title('Which extra reading helps?','Polarization estimate')+
      small('The synthetic observer chooses spatial order '+fit.n+' at bin '+fit.bin+' to distinguish the two plane responses. It estimates the power fraction in plane one from a single signed complex gain.')+
      stats([['Estimated',fmt(fit.ratio,5)],['Prepared',fmt(fit.reference,5)]])+
      small('Independent check at the selected drive above. Relative error over the full record is '+fmt(r.err,5)+' with both planes and '+fmt(r.err_one,5)+' with only one.')),
      panel(title('The early failure stays visible','n = 11 · drive 0.13306')+
        table(['Start','One plane','Two planes'],D.control.filter(r=>r.n===11&&r.start).map(r=>[r.start,fmt(r.one,5),fmt(r.two,5)]))+
        small('The early field is still changing. Two planes improve the fit without fully explaining it. These numbers come from the RFR simulation, independent of the light and sound calibration.')));
};
function cancellation(){
  const j=S.count,m=S.n,s=S.polarity,theta=S.site/j;
  const val=t=>sub(phase(t),mul(phase((m-1)*t),s));
  const p=seq(j).map(i=>norm(val(i/j)));
  let out='';
  for(let k of [1,2])out+=dot([138,141],44*k,'none',grid,.9);
  for(let i of seq(j)){
    const tip=xy(T*i/j-PI/2,44*p[i],138,141),base=xy(T*i/j-PI/2,98,138,141);
    out+=line([138,141],base,grid,.8,'2 3')+line([138,141],tip,jade,2)+dot(tip,3.6,jade)+dot(base,i===S.site?5.4:2.8,i===S.site?gold:sky);
  }
  const point=(t,r)=>xy(T*t-PI/2,44*r,138,141);
  out+=path(pts(288,t=>point(t,norm(val(t)))),sky,1.7,.82)+dot(point(theta,p[S.site]),5,gold)+txt(138,266,'Sampled magnitude','major');
  const A=phase(theta),B=mul(phase((m-1)*theta),-s),C=zadd(A,B),P=v=>[389+53*v[0],141-53*v[1]];
  out+=line([273,141],[505,141],grid)+line([389,25],[389,257],grid)+dot([389,141],53,'none',grid,.9);
  const origin=[389,141];
  if(norm(C)>.01)out+=arrow(origin,P(C),gold,2.6);
  out+=arrow(origin,P(A),jade,3.8)+arrow(P(A),P(C),pink,2.2)+dot(P(C),5.5,gold)+txt(389,266,'Two contributions','major');
  return {graphic:svg(525,281,out,'Continuous angular amplitude and sampled sites with two phasors at the selected site'),peak:max(...p),current:p[S.site]};
}
function radialSpectrum(r){
  let marks='';
  const a=r.radial.amplitudes,ymax=max(...a)*1.04;
  for(let j of seq(25)){
    const x=28+j*15,h=130*a[j]/ymax;
    marks+=rect(x,167-h,9,h,j===r.radial.first[0]?gold:jade,1.5);
    if(j%3===0||r.radial.first.includes(j))marks+=txt(x+4.5,185,j,'little');
  }
  return svg(418,208,txt(15,21,'RMS over sites','','start')+txt(405,21,'Bins / 128 steps','','end')+
    marks+line([19,167],[403,167]),'Spatial root mean square of the signed radial interaction at the first 25 bins');
}
pages.masking=()=>{
  const p=cancellation(),row=D.mix[S.mix],d=row.radial;
  const label=S.n===2?'The two angular orders coincide':S.n===11?'Nine equally spaced pickups alias the orders':'The cancellation is local';
  return layout(fig('A quadratic response','Bin 6 / 128',p.graphic,
       [['b','Continuous magnitude'],['','Direct'],['p','Mixed'],['g','Selected sum']],
       'At the left, radius measures amplitude at each angle. At the right, arrows add as complex numbers. A zero total can hide two unit contributions.'),
    flags('n','Upper angular order n',[[2,'2'],[3,'3'],[11,'11']])+
    flags('count','Number of angular pickups',[[9,'9 stations'],[18,'18 stations']])+
    slider('site','Pickup index',S.site,0,S.count-1)+
    flags('polarity','Sign of the upper input',[[1,'Original'],[-1,'Reversed']])+
    stats([['Here',fmt(p.current,4)],['Largest sampled',fmt(p.peak,4)]])+
    note(label,S.n===2?'With the original sign every angle cancels. More positions cannot help. A sign change separates the two signals.':S.n===11?'At the original sign the nine readings vanish. Eighteen pickups include intermediate angles with magnitude 2.':'At angle zero the direct and mixed terms can cancel. Move around the circle to find where they separate.',p.peak<1e-9))+
    halves(panel(title('Recover both contributions','Two signed exposures')+
      eq('Y±(θ) = exp(iθ) ∓ exp(i(n−1)θ)')+
      small('For y = v − v² and input bins 6 and 12, the difference frequency is also 6. Half the sum of the two runs keeps the direct term. Half the reversed result minus half the original keeps the interaction.')+
      stats([['Direct recovered','1.000'],['Mixed recovered','1.000']])+
      small('These identities use this exact quadratic model. A negative frequency, a negative amplitude and a nonlinear mixing product describe different operations.')),
    panel(title('A separate lattice test','Opposite vortex directions')+
      choose('mix','RFR control',[[0,'Amplitude 0.001'],[1,'Amplitude 0.0005'],[2,'Amplitude 0.00025'],[3,'Cross product removed'],[4,'Second bin 13'],[5,'Prepared at step 1920']])+
      small('Drive spatial orders 11 and 16. Four sign choices isolate the mixed term. Compare a local maximum with the magnitude of the spatial mean at the same bin.')+
      stats([['Bin',d.first[0]],['Local max',fmt(d.local_max)],['Mean',exp(d.global_at_max)]])))+
    halves(fig('Radial interaction','RFR simulation',radialSpectrum(row),[['g','Largest line'],['','Other lines']],
      'The signed interaction is divided by the product of the two input amplitudes. The bars show RMS after resolving the local phases.'),
      panel(title('Why the whole field can look quiet','Spatial averaging')+
        small('Shifting both grid axes by 18 sites reverses the order-11 pattern and preserves order 16. With a uniform starting field, the mixed response at the shifted site has the opposite sign. The spatial average cancels those pairs.')+
        note('A test of the mechanism','The radial term predicted by the local norm constraint has relative error '+exp(row.prediction_error)+'. Removing the cross product still leaves strong lines. This example does not need a knotted path to produce masking.')+
        small('For a nonuniform starting field the half-period symmetry need not be exact. All values shown are from synthetic runs.')));
};
