"use strict";
// k is a sample index. The superscript on i is an actual power.
function signState(){
  const {clock:j,wind:w,quarter:k,sense:d}=S;
  const r=mod(d*k,4),angle=j/9+d*(w+k/4);
  const u=mod(4*j+9*r,36),[station,bit,negative]=D.phase_clock.clock.addresses[u];
  return {j,w,k,d,r,angle,u,station,bit,negative};
}
function signDial(){
  const {j,k,d,angle,w,u}=signState();
  const C=[165,156],at=(v,r)=>xy(-PI/2-T*v,r,...C);
  let draw=dot(C,113,'none',grid,1.3)+dot(C,91,'none',grid,1,1);
  for(let i of seq(36)){
    const major=i%4===0;
    draw+=line(at(i/36,major?102:107),at(i/36,115),major?jade:i%2?gold:lilac,major?2.5:1);
    if(major){
      const [x,y]=at(i/36,132);
      draw+=txt(x,y+5,i/4,i/4===j?'major t':'');
    }
  }
  for(let l of seq(4)){
    const a=j/9+d*l/4;
    draw+=line(C,at(a,87),grid,1,'3 4')+dot(at(a,91),4.2,l===0?jade:l===2?lilac:gold);
  }
  if(k||w)draw+=path(pts(98,t=>at(j/9+d*t*(w?1:k/4),99)),gold,2,.87);
  draw+=arrow(C,at(j/9,104),jade,2.4)+arrow(C,at(angle,95),gold,3.1)+dot(C,5,chalk);
  draw+=txt(165,318,'Mark '+j+'  ·  '+(10*u)+'°','major');
  draw+=txt(400,52,'PHASE STEPS','little')+line([343,64],[455,64]);
  const factors=d===1?['ψ','iψ','−ψ','−iψ']:['ψ','−iψ','−ψ','iψ'];
  for(let n of seq(4)){
    const y=95+44*n;
    if(n===k)draw+=rect(337,y-23,130,35,'#24505a',6);
    draw+=txt(354,y,'k='+n,n===k?'g':'','start')+txt(439,y,factors[n],n===k?'major g':'major');
  }
  draw+=txt(398,283,'Full turns','little')+txt(398,307,pm(d*w,0),'major l');
  return svg(487,335,draw,'Nine original phase positions, eighteen signed positions and thirty-six positions with the quarter offset');
}
function quarterPulse(){
  const {j,angle}=signState(),base=j/9,Y=angle-base;
  const u=seq(4).map(l=>1+S.arm**2+2*S.arm*cos(T*(Y+l/4)));
  let o='';
  for(let l of seq(4)){
    const x=37+102*l,h=u[l]*36;
    o+=rect(x,184-h,51,h,l%2?gold:jade,4)+txt(x+25.5,175-h,fmt(u[l],1),l%2?'g':'t')+txt(x+25.5,205,(90*l)+'°');
  }
  o+=line([16,184],[412,184])+txt(214,235,'Extra phase on the test arm');
  return {chart:svg(440,248,o,S.arm?'Four intensities with a coherent reference':'Four equal intensities with no reference'),
    intensities:u,x:S.arm?(u[0]-u[2])/4:null,y:S.arm?(u[3]-u[1])/4:null};
}
pages.sign=()=>{
  const {j,k,w,d,angle,bit,negative}=signState();
  const checked=contourReading(),link=quarterPulse(), data=D.quarter.calibration[S.medium], row=waveData();
  const q=row.q;
  const rotate=([a,b])=>[a*cos(T*angle)-b*sin(T*angle),a*sin(T*angle)+b*cos(T*angle)];
  const y=rotate(q.slice(0,2)).concat(rotate(q.slice(2)));
  const diagram=fig('Signed phase · 0–8',tag9(S.layer)+' · '+domainName9(S.layer),signDial(),
    [['','Selected station'],['g','Quarter phase'],['l','Opposite representative']],
    'The outer numbers are the nine stations. The marker '+tag9(S.layer)+' selects the '+domainName9(S.layer).toLowerCase()+' chart. The four inner positions show the quarter sequence starting at the selected station. ψ in the key is the field at that starting station.');
  return layout(diagram,layerControl()+slider('clock','Starting station j',j+' / 8',0,8)+
    flags('sense','Direction d',[[1,'+ Forward'],[-1,'− Reverse']])+
    flags('quarter','Sample index k',[[0,'0 · 0°'],[1,'1 · 90°'],[2,'2 · 180°'],[3,'3 · 270°']])+
    slider('wind','Complete turns w',w,0,4)+
    buttons([['backward','− ¼ turn'],['advance','+ ¼ turn'],['resetSign','Reset']]).replace('id="a-'+(d===1?'advance':'backward')+'"',s=>s+(k===3&&w===4?' disabled':''))+
    stats([['Station',j],['Quarter bit',bit],['Half bit s',negative?'1 · −':'0 · +']])+
    note('Reading '+(k+1)+' of 4 · sample k = '+k,'ψ<sub>'+w+','+k+'</sub> = '+['','i','−','−i'][mod(d*k,4)]+'ψ<sub>start</sub>. The subscripts count full turns and quarter samples. A change of w alone has no effect on the phase hand.')+
    small('Bare 9 is the Euclidean label. The explicit plus in +9 selects the sphere. Station 0 stays on the dial. <a href="#domains">Test the geometry with the observer →</a>'))+
    halves(panel(title('One field, four real coordinates','From Wave path · P₂')+
      flags('medium','Coherent acquisition',[['sound','Sound'],['light','Light']])+
      table(['Component','Reference ψ*','At this sample'],q.map((v,i)=>[['Re F','Im F','Re R','Im R'][i],pm(v,4),pm(y[i],4)]))+
      small('ψ* is the normalized pair of raw branches at P₂. The station first turns it through '+40*j+'°. The signed quarter steps then act on both components. <a href="#paths">Set the drive and gap →</a>')+
      stats([['Smith gap',fmt(norm(sub(spherePoint(y.slice(0,2),y.slice(2)),row.a)),5)],['Field gap',fmt(norm(sub(y,q)),4)]])),
      panel(title('One bit more than the signed clock','36 phase positions')+
        eq('ψ<sub>w,k</sub> = exp(2πi [j/9 + d(w + k/4)]) ψ<sub>*</sub>')+
        small('For d = +1 the four factors are 1, i, −1, −i. For d = −1 the middle turn is still negative, while the quarter turns exchange signs.')+
        small('Write d k modulo 4 as a + 2s with a and s each zero or one. The bit a keeps the quarter offset. The half bit s selects the negative representative. The tagged address pairs the phase with one of −9, 9 or +9. Winding needs a separate contour reading. Every address maps to (4j + 9a + 18s) modulo 36. The result has 10° spacing.')+
        eq('Current address · ('+tag9(S.layer)+', '+signState().u+') · 3 × 36 = 108 labels')+
        note('A complete turn needs a record','A single endpoint cannot say how many times the fibre was traversed. Count signed increments between visits under a speed bound. <a href="#fibres">Test the winding counter →</a>')))+
    halves(fig('Read the relative phase',S.arm?'Reference + sample':'Sample only',link.chart,[['','Real pair'],['g','Imaginary pair']],
      S.arm?'Each bar is the squared amplitude after combining two unit fields. The reference stays at the starting station. Compare opposite bars to recover the signed link.':
        'The phase still advances but each of the four measured powers stays at one. Without the reference, the positive and negative fields have identical readings.'),
      panel(title('Can we read the direction?','Coherent comparison')+
        flags('arm','Reference arm',[[1,'On'],[0,'Off']])+
        stats([['Real part',S.arm?pm(link.x):'Unknown'],['Imaginary part',S.arm?pm(link.y):'Unknown']])+
        (S.arm?eq('Re = (I₀ − I₂)/4 · Im = (I₃ − I₁)/4')+
          small(k%2?'From this sample index the signed imaginary part identifies the '+(link.y*(k===1?1:-1)>0?'forward':'reverse')+' step.':'Both directions agree at this index. Select k = 1 or k = 3 to separate them.'):
          note('Direction unresolved','Equal powers here cannot tell us the phase. The field values above are the model inputs. Switch on the reference to measure their phase difference.'))+
        small('The four settings in the plot are a second phase scan applied only to the sample arm. A common phase on a single isolated field leaves its squared norm and all local Dirac bilinears unchanged.')+
        note('Synthetic '+S.medium+' check',data.trials+' route tests used eight links each. Largest phase error was '+exp(data.noisy_turn_error)+' turn. The traces used two calibrated pickups and a common reference. No hardware data were used.')))+
    contourBlock(checked)+
    halves(panel(title('When harmonics overlap','A separate band-limited test')+
      table(['Measured reference angles','Rank'],[['Four quarter turns',4],['Clock 0–8',9],['Clock + 90°',10],['Clock + 90° and 270°',11]])+
      small('Here an arbitrary even spectrum from −8 to 8 is mixed with a first harmonic. The nine samples merge order 1 with −8. Adding both quarter offsets completes the 11-dimensional model. A third harmonic would invalidate the four-step isolation.')),
      panel(title('What changes sign?','Control distinctions')+
      table(['Operation','Effect'],[['Both components reverse','All local bilinears stay fixed'],['Only the return reverses','Relative phase shifts by π'],['Reverse the winding','Increments reverse, geometry stays'],['Switch −9 to +9','Change chart, keep the same phase'],['Spatial spin-½ rotation by 2π','Spinor acquires a minus sign']])+
      small('The two-channel wave is a synthetic field. Treating the same two numbers as a Dirac sector is an additional model. A full common phase turn and a full spatial spin rotation act differently.')));
};
function addQuarter(step){
  const n=clamp(S.sense*(S.wind*4+S.quarter)+step,-19,19);
  if(n!==0)S.sense=Math.sign(n);
  S.wind=Math.floor(abs(n)/4);S.quarter=abs(n)%4;
}
actions.advance=()=>addQuarter(1);
actions.backward=()=>addQuarter(-1);
actions.resetSign=()=>Object.assign(S,{clock:0,quarter:0,wind:0,sense:1,arm:1,contour:24,walkSense:1,grid9:0});
