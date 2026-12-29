"use strict";
// Preserve bare 9 and explicitly positive +9 as text.
// Numeric layer indices give the actual curvature parameter in the chart.
const tag9=k=>D.geometry9.clock.tags[k];
const domainName9=k=>D.geometry9.clock.names[k];
const readName9=label=>domainName9([-1,0,1].find(g=>tag9(g)===label));
const chartRadius9=k=>k===-1&&S.rad===50?9/sqrt(319):.45;
const chartHue9=k=>[pink,gold,jade][1+k];
const nameHue9=k=>['p','g','t'][1+k];
const multiply9=([a,b],[c,d])=>[a*c-b*d,a*d+b*c];
const times9=(a,p)=>multiply9(a,phase(p));
const divide9=([a,b],[c,d])=>[(a*c+b*d)/(c*c+d*d),(b*c-a*d)/(c*c+d*d)];
const plus9=a=>a.reduce((x,y)=>zadd(x,y),[0,0]);
const magnitude9=q=>dotprod(q,q);
const trial9=()=>D.geometry9.probe;
const rate9=()=>S.line9*S.drive*(S.medium==='sound'?1000:299792458/550e-9);
const frequency9=()=>S.medium==='sound'?fmt(rate9(),1)+' Hz':fmt(rate9()/1e12,2)+' THz';
const vertex9=()=>S.reverse?[0,3,1,0]:[0,1,3,0];
const common9=()=>signState().angle;
const gap9=()=>S.line9*(11/8*S.drive*S.gap+S.hand/4);
const baseAngles9=seq(9).map(j=>j/9);
const other9=b=>seq(b).map(j=>(j+.5)/b);

function chartRows9(){
  const Y=S.offset/360+common9()-gap9(),orders=S.mode9;
  return [-1,0,1].map(k=>{
    const r=chartRadius9(k), a=orders*turn(vertex9(),k,r);
    return {k,r,a,initial:Y,final:Y+a,power:1-S.balance/100};
  });
}
function onDisc9(k,r,cx,cy){
  const radius=37,at=j=>xy(-T*j/9-PI/2,radius,cx,cy);
  let g=dot([cx,cy],radius,'none',grid,.9);
  const disc=w=>[cx-radius*w[1]/(r*(1+w[2])),cy-radius*w[0]/(r*(1+w[2]))];
  const v=vertex9(), hue=chartHue9(k);
  // Positive interpolation on the two lifted quadrics, followed by
  // central projection. The flat case is a straight segment.
  for(let j=0;j<3;j++){
    const a=curved(r,T*v[j]/9,k),b=curved(r,T*v[j+1]/9,k);
    const edge=pts(36,t=>{
      const w=tween(a,b,t),length=sqrt(k*(w[0]**2+w[1]**2)+w[2]**2);
      return disc(mul(w,1/length));
    });
    g+=path(edge,hue,2);
    if(j===2)g+=arrow(edge[12],edge[18],chalk,1.4);
  }
  for(let j of seq(9))g+=dot(at(j),v.includes(j)?3.8:2.2,v.includes(j)?hue:sky,ink,.5);
  return g;
}
function traces9(rows){
  const x=51, w=475;
  let g=txt(x,21,'CHART','little')+txt(229,21,'ONE DRIVE CYCLE','little')+txt(405,21,'RETURN','little');
  for(let {k,r,initial,final,a,power} of rows){
    const y=99+132*(k+1), hue=chartHue9(k), cls=nameHue9(k);
    if(k===S.layer)g+=rect(3,y-60,w-6,124,'#2c5661',10,.75);
    g+=onDisc9(k,r,x,y-5);
    g+=txt(x,y+50,tag9(k),'major '+cls);
    for(let j of seq(5))g+=line([113+57.5*j,y-41],[113+57.5*j,y+31],grid,.7,'2 4');
    g+=line([113,y-5],[343,y-5],grid);
    const wave=p=>pts(208,t=>[113+230*t,y-5-35*sqrt(power)*cos(T*(p-S.line9*t))]);
    g+=path(wave(initial),chalk,1.5,.86,'none','5 4')+path(wave(final),hue,2.3);
    g+=txt(227,y+50,domainName9(k),'major '+cls);
    const axis=[405,y-5],at=v=>xy(-T*v,33,...axis);
    g+=dot(axis,33,'none',grid,.9)+line([368,y-5],[442,y-5],grid)+line([405,y-42],[405,y+32],grid);
    if(power>0)g+=arrow(axis,at(a),hue,2.5)+dot(at(a),4,hue);
    g+=dot(axis,3,chalk)+txt(405,y+50,power?deg(a):'No return',cls);
    if(k<1)g+=line([9,y+68],[w-9,y+68],grid,.7);
  }
  return svg(w,433,g,'The same temporal harmonic before and after angular transport through the hyperbolic, Euclidean and spherical triangles.');
}

// Live observer. Clockwise and counterclockwise use the same cosine.
// Only the simulator receives the generating geometry. The classifier
// receives a scalar contrast, the chosen order and the uncertainty.
function identify9(x,m,error){
  if(!Number.isFinite(x) || !Number.isFinite(error) || error<0)return null;
  const bands={
    5:[[-1,-.404],[1,1],[.455,.456]],
    6:[[-1,-.727],[1,1],[.250,.251]],
    7:[[-1,-.856],[1,1],[.033,.034]]
  }[m];
  if(!bands)return null;
  const possible=[-1,0,1].filter(k=>x>=bands[k+1][0]-error&&x<=bands[k+1][1]+error);
  return possible.length===1?tag9(possible[0]):null;
}
function extract9(values,m){
  const bins=seq(9).map(j=>mul(plus9(baseAngles9.map((t,i)=>times9(values[i],(8-j)*t))),1/9));
  const b=values.length-9;
  if(m===0)return bins[8];
  const rows=other9(b).map((z,i)=>{
    const base=plus9(bins.map((c,j)=>times9(c,(j-8)*z)));
    const res=divide9(sub(values[9+i],base),sub([1,0],phase(-9*z)));
    return times9(res,-m*z);
  });
  return mul(plus9(rows),1/b);
}
function acquire9(m,b,h,theta){
  // A full signed band at the selected temporal harmonic. Plant a
  // cancelling partner in the chosen native bin before transport.
  const F=sqrt(S.balance/100),R=sqrt(1-S.balance/100);
  const index=seq(17).map(j=>j-8),carrier=common9(),u=S.offset/360+carrier;
  const f=index.map(j=>mul(phase(carrier+j/13),F*(j===m?1:.08)));
  const r=index.map(j=>mul(phase(u+j/17),R*(j===m?1:.08)));
  r[m+8]=mul(phase(u),R);
  if(m)r[m-1]=mul(r[m+8],-1);
  const sites=baseAngles9.concat(other9(b));
  const sample=(t,after)=>{
    const forward=plus9(f.map((c,i)=>times9(c,index[i]*t)));
    const ret=plus9(r.map((c,i)=>times9(c,index[i]*(t+(after?theta:0)))));
    const p0=zadd(forward,ret),p1=zadd(times9(forward,h),times9(ret,-h));
    return divide9(sub(times9(p0,h),p1),[0,2*sin(T*h)]);
  };
  const raw=sites.map(t=>sample(t,false)), transported=sites.map(t=>sample(t,true));
  const native=mul(plus9(baseAngles9.map((t,i)=>times9(raw[i],-m*t))),1/9);
  const a=extract9(raw,m),c=extract9(transported,m);
  if(norm(a)<1e-7)return {x:null,native:norm(native),a,c};
  const x=(magnitude9(zadd(a,c))-magnitude9(sub(a,c)))/(4*magnitude9(a));
  return {x,native:norm(native),a,c};
}
function observe9(){
  const data=trial9(),budget=S.probe9, option=S.test9;
  const chosen=data.budgets.find(p=>p.budget===budget);
  const m=option===2?0:option===1?1:chosen?.order??0;
  const b=m?max(m,9-m):0, h=gap9(), retry=abs(sin(T*h))<.2;
  const report={m,b,retry,conclusion:null,x:null,chosen,sites:0};
  if(option===0&&!chosen)return {...report,why:'The first nine readings merge each nonzero order with a second one. At least five extra angles are needed for a guaranteed single coefficient in this band.'};
  if(!S.arm)return {...report,why:'The coherent reference is off. Single-arm power alone cannot determine this comparison.'};
  const vertices=option===1?[0,3,6,0]:vertex9();
  if(option===1&&S.reverse)vertices.reverse();
  const angle=turn(vertices,S.layer,chartRadius9(S.layer));
  const observed=acquire9(m,b,retry?S.line9/10:h,angle);
  Object.assign(report,observed,{sites:9+b});
  if(observed.x===null)return {...report,why:'No return component has been detected at this order. Reduce forward power in Wave path or restore the mixed input.'};
  if(!m)return {...report,why:'Every chart has the same order-zero multiplier. The neutral label 9 needs positive evidence of a flat return on a discriminating test.'};
  if(option===1){
    const row=data.unit_regular;
    const choices=[[1,row.sphere],[-1,row.hyp],[-1,row.matched],[0,[data.scale]]];
    const matches=choices.filter(([,a])=>abs(observed.x-a[0]/data.scale)<.001);
    // Even with the full radius interval allowed, the two equal real
    // measurements at the matched endpoint cannot be told apart.
    if(matches.length===1&&matches[0][0]===0)report.conclusion=tag9(0);
    else if(matches.length===1&&matches[0][0]===-1)report.conclusion=tag9(-1);
    report.why=report.conclusion?'The measured contrast selects one label for the two benchmark radii.':'At the matched radius both curved layers give 0.40279. Either −9 or +9 fits this reading. Use the observer’s triangle to separate them.';
  }else{
    report.conclusion=identify9(observed.x,m,.001);
    report.why=report.conclusion?'Only one calibrated interval fits the coherent contrast. Reverse the triangle. The phase changes direction and its cosine stays fixed.':'The measurement does not select a unique interval. Keep the label unresolved.';
  }
  return report;
}
function sampling9(r){
  const C=[128,128], pos=(t,h)=>xy(-PI/2-T*t,h,...C);
  let g='';
  for(const radius of [54,87,113])g+=dot(C,radius,'none',grid,.9,.8);
  for(const [j,t] of baseAngles9.entries()){
    g+=line(C,pos(t,87),grid,.8,'3 5')+dot(pos(t,87),5.3,jade)+txt(...zadd(pos(t,103),[0,5]),j);
  }
  if(r.sites)for(const t of other9(r.b)){
    g+=line(pos(t,52),pos(t,78),gold,1.2,'2 4')+dot(pos(t,54),5.4,gold);
  }
  g+=txt(128,123,r.sites?'9 + '+r.b:'9','major')+txt(128,144,'ANGLES','little');
  const plan=trial9();
  g+=txt(270,36,'EXTRA','little','start')+txt(332,36,'MODE','little','start')+txt(458,36,'GAP','little','end');
  for(let q of plan.budgets.slice(0,3)){
    const i=q.budget-5,y=74+56*i,active=S.test9===0&&r.m===q.order;
    if(active)g+=rect(258,y-24,221,49,'#24505a',7);
    const cls=active?'major g':'';
    g+=txt(281,y,q.budget,cls)+txt(346,y,q.order,cls)+txt(457,y,fmt(q.gap[0]/plan.scale,4),cls,'end');
    g+=line([272,y+12],[453,y+12],grid,3)+line([272,y+12],[272+181*q.gap[0]/plan.scale,y+12],active?gold:jade,3);
  }
  g+=txt(370,236,'Larger gap is better','little');
  return svg(491,258,g,'Nine native angular samples and the additional angles for one selected harmonic. The table shows worst-case real-return gaps.');
}
function probePanel9(r){
  const missing=r.x===null;
  const pos=S.test9===1?'0 → 3 → 6 → 0':S.test9===2?'Order zero':'0 → 1 → 3 → 0';
  const adapt=r.retry&&r.sites;
  const extraGap=(S.medium==='sound'?343:550)*4/(55*S.drive);
  return halves(fig('Where to measure',pos,sampling9(r),[['','Original stations'],['g','Extra angles']],
      'The observer scores seven triangle shapes at eight angular orders. The test menu sets the maximum number of extra angles. The extra angles are shared by the scans before and after transport. Each angle uses two coherent pickups.'),
    panel(title('Can the observer identify the chart?','Separate calibration signal')+
      choose('test9','Test',[[0,'Choose a triangle and angular order'],[1,'Regular triangle · order 1 · 8 extra'],[2,'Mean only · order 0']])+
      (S.test9===0?flags('probe9','Extra angular positions available',[[0,'None'],[5,'5'],[6,'6'],[7,'7'],[8,'8']]):'')+
      flags('arm','Coherent reference',[[1,'On'],[0,'Off']])+
      stats([['Pilot order',r.sites?r.m:'—'],['Contrast X',missing?'—':pm(r.x,5)],['Read label',r.conclusion??'Withheld']])+
      note(r.conclusion?'Observed '+r.conclusion+' · '+readName9(r.conclusion):'Geometry unresolved',r.why,!r.conclusion)+
      (adapt?note('The observer used a second gap','The starting gap makes this temporal line difficult to separate. A spacing of '+fmt(extraGap,3)+(S.medium==='sound'?' mm':' nm')+' gives a tenth of the fundamental wavelength and separates all four temporal lines. The upper traces keep the original gap.'):'')+
      small('The pilot is a separate prepared angular mixture on the selected temporal line. Its order can differ from the one illustrated above. Each label is inferred from X alone, within the stated calibration.')));
}
function evidence9(report){
  const rec=D.calibration9[S.medium], pair=report.m&&report.sites;
  return halves(panel(title('Which harmonics are hidden?','Angular sampling')+
      (pair?note('Orders '+report.m+' and '+fmt(report.m-9,0)+' share a bin',
          'The input sets their coefficients opposite. The original bin magnitude is '+fmt(report.native,5)+'. The '+report.b+' additional readings recover magnitude '+fmt(norm(report.a),5)+'.'):
        small('Select an angular probe with the reference on and a nonzero return to see the cancellation.'))+
      table(['Extra positions','Reachable |m|'],[['0','0 only'],['5','4, 5'],['6','3–6'],['7','2–7'],['8','1–8']])+
      small('These costs apply to isolating one requested coefficient in a general band from −8 to 8. Eight extra angles also suffice for the full band if the observer uses all 17 complex samples. A common phase change at the original stations cannot reveal an extra angular order.')),
    panel(title('What the test establishes','Synthetic '+S.medium+' · saved replay')+
      stats([['Mixtures',rec.scenes],['Temporal lines',rec.lines],['Lines retried',rec.gap_retries]])+
      small('All '+rec.lines+' labels were recovered in the saved trials. The retries shared '+rec.additional_batches+' second scans. Maximum contrast error '+fmt(rec.max_contrast_error,6)+' with complex sensor error bounded by '+fmt(rec.noise_per_complex_sample,4)+'. The interactive calculation uses a clean line and a 0.001 contrast tolerance.')+
      small('The spherical chart uses ρ = 9/20. The hyperbolic calibration allows 9/20 ≤ ρ ≤ 9/√319. The regular test compares the two endpoints. Both media use one normalized model and random seed. Recalibrate outside this range.')+
      small('An absent or incorrectly isolated pilot, an unknown scale, higher orders or a time-varying chart may break this test. The residual remains separate from the three labels.')+
      small('<a href="#triangle">Inspect both triangles →</a> &nbsp; <a href="files/Fibre-Transport.pdf#page=27">Read the derivation →</a>')));
}
pages.domains=()=>{
  const rows=chartRows9(),chosen=rows[S.layer+1], report=observe9(),sound=S.medium==='sound';
  const label=tag9(S.layer),first=chosen.power>0, unit=sound?' mm':' nm',ref=sound?343:550;
  const card=fig('Return branch · '+frequency9(),vertex9().join(' → '),traces9(rows),
    [['b','Input · dashed'],['p','−9'],['g','9'],['','+9']],
    'Each row follows the same station sequence along geodesics in its own chart. Curves show the real part of the return branch. The arrows show its phase change. The highlighted row is the simulated input, available even when the observer cannot infer the label.');
  const settings=layerControl()+
    flags('medium','Medium',[['sound','Sound'],['light','Light']])+
    slider('drive','Fundamental frequency',sound?fmt(1000*S.drive,0)+' Hz':fmt(S.drive*299792458/550e-9/1e12,2)+' THz',.5,2,.01)+
    slider('gap','Base pickup spacing',fmt(S.gap*ref,2)+unit+(abs(S.gap-2/11)<1e-12?' · 2/11 λ₀':''),.001,.65,.0001)+
    flags('line9','Temporal harmonic n',[[1,'1'],[2,'2'],[3,'3'],[4,'4']])+
    slider('mode9','Angular order m',pm(S.mode9,0),-8,8)+
    flags('reverse','Triangle direction',[[0,'Forward'],[1,'Reverse']])+
    flags('rad','Hyperbolic radius',[[45,'Equal · 0.45'],[50,'Matched · 9/√319']])+
    stats([['Input label',label],['Frequency',frequency9()],['Phase shift',first?deg(chosen.a):'No return']])+
    (first?'':note('Return absent','The forward branch has all the power. Restore a mixed wave below.',true))+
    buttons([['demo9','Reset mixture'],...(report.sites?[['sample9','Use pilot order']]:[])])+
    buttons([['toHarmonics','See a matrix cell of this order ↗']])+
    small('<a href="#forecast">Jump to the frequency prediction test ↓</a>')+
    note('Observer · '+(report.conclusion??'Withheld'),report.conclusion?
      'The separate order-'+report.m+' probe gives X = '+pm(report.x,5)+'. See the extra angles below.':
      'No unique label from this test. See the calibration controls below.',!report.conclusion);
  const state=signState();
  return layout(card,settings)+
    halves(panel(title('What travels with the wave?','Time and geometry')+
      table(['Chart','κ','Return phase','Real part of Gᵐ'],rows.map(z=>[tag9(z.k)+' '+domainName9(z.k),pm(z.k,0),deg(z.a),pm(cos(T*z.a),5)]),S.layer+1)+
      small('A static chart rotates the return by Gᵐ. The table shows the multiplier even if the return branch is absent. A temporal line at n times the drive stays at that frequency. Order m = 0 returns unchanged in all charts.')+
      small('The three signs use text labels. As numbers 9 and +9 would coincide. A missing measurement stays unresolved.')),
      panel(title('Same field, different controls','Linked to the clock and wave path')+
        slider('balance','Forward power',S.balance+'%',0,100)+
        flags('quarter','Whole-field quarter step k',[[0,'0'],[1,'1'],[2,'2'],[3,'3']])+
        stats([['Station',state.j],['Clock sample',state.w+', '+state.k],['Added gap',S.hand?S.hand+' / 4 λ':'None']])+
        small('A common phase rotates both branches. Moving the pickups shifts them in opposite directions. At the reference drive with no extra displacement, 2/11 of the reference length is a quarter wavelength in this model. It separates the fundamental but is blind on lines 2 and 4. The gap and added displacement are shared with the wave path. The harmonic number multiplies the whole displacement phase.')+
        small('<a href="#sign">Inspect the clock →</a> &nbsp; <a href="#paths">Set launch phase and gap →</a>')))+
    probePanel9(report)+'<div id="forecasts">'+forecastPanel9()+'</div>'+evidence9(report)+
    details('Read the observation law',eq('ψ(g, w, k) ∝ exp(−2πi n f t) · ( F exp(iφ), R exp(−iφ) Gᵐ )')+
      small('The field dra.wave.chart v1.0 maps −9, 9 and +9 to κ = −1, 0 and +1. The common factor includes the station phase and quarter step. Here φ = 2π n (11/8 × drive × base spacing + displacement). G is the chart return around the selected triangle. The experiment varies m independently of n. This is a synthetic, nondispersive transfer model.')+
      eq('X = ( |A + B|² − |A − B|² ) / (4 |A|²)')+
      small('A and B are the recovered pilot coefficients before and after the loop. If B = Gᵐ A and A is nonzero then X = Re(Gᵐ). Changing direction conjugates G. The pilot uses the selected angular mixture before and after transport, with additional positions at (2j + 1)/(2b) turns for b extra sites.'));
};
actions.demo9=()=>Object.assign(S,{drive:1,gap:2/11,hand:0,balance:75,offset:38,quarter:1,clock:0,wind:0,sense:1,arm:1,reverse:0,rad:45,line9:1,mode9:7,probe9:7,test9:0,check9:0});
actions.toHarmonics=()=>{
  if(Math.floor(S.cell/9)-S.cell%9!==S.mode9)S.cell=S.mode9>=0?9*S.mode9:-S.mode9;
  location.hash='harmonics';
};
actions.sample9=()=>{const r=observe9(); if(r.sites)S.mode9=r.m};
