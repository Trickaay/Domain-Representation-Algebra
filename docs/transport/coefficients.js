"use strict";
function radialLinks(k,b){
  const xy=v=>[193+285*wrap(v[0]),162-245*wrap(v[1])];
  let paper='';
  for(let t of [-.5,-.25,0,.25,.5])paper+=line([193+285*t,39.5],[193+285*t,284.5],grid)+line([50.5,162-245*t],[335.5,162-245*t],grid);
  const locations=seq(17).map(j=>[wrap((j-8)*b[0]),wrap((j-8)*b[1])]);
  for(let i of seq(17)){
    const pos=xy(locations[i]);
    paper+=dot(pos,i-8===k?11:5,i-8===k?gold:jade);
    if(i-8===k)paper+=txt(pos[0],pos[1]-15,pm(i-8,0),'g');
  }
  const gap=min(...locations.flatMap((p,i)=>locations.slice(i+1).map(q=>max(...sub(p,q).map(x=>abs(wrap(x)))))));
  paper+=txt(51,18,'Second link · turns','','start')+txt(194,310,'First link · turns');
  return {plot:svg(390,324,paper,'Seventeen candidate radial carriers on a pair of phase circles'),gap};
}
function beatChart(V,angle){
  const X=j=>31+385*j,Y=h=>120-42*h;
  let art=line([31,120],[416,120],grid);
  for(let j of seq(5)){
    art+=line([X(j/4),22],[X(j/4),217],grid,1,'4 4')+txt(X(j/4),236,['0','¼','½','¾','1'][j]);
  }
  const curves=[t=>-2*V*sin(T*t),t=>1+2*V*cos(T*t),t=>-.25-V*cos(T*t)];
  for(let [j,f] of curves.entries()){
    const col=[jade,gold,pink][j];
    art+=path(pts(144,t=>[X(t),Y(f(t))]),col,2.5)+dot([X(angle),Y(f(angle))],5,col);
  }
  art+=line([X(angle),10],[X(angle),217],chalk,1.4)+txt(227,265,'Beat time in turns');
  return svg(449,279,art,'Radial and angular current components and scalar bilinear over one beat');
}
pages.lift=()=>{
  const V=S.visibility/100,t=S.time/100,c=V*cos(T*t),s=V*sin(T*t),rho=2.25+c,jr=-2*s,jp=1+2*c,z=(-.25-c)/rho;
  const den=256*V**4-1440*V**2+3321,lam=512*V*V/den;
  const links=S.az===1?[1/17,4/17]:S.az===2?[1/4,1/5]:[1/4,1/2],a=radialLinks(S.carrier,links);
  return layout(fig('The ring at r = 1','Illustrative field',beatChart(V,t),
    [['','Radial jᵣ'],['g','Azimuthal jφ'],['p','Scalar S']],
    'At full visibility the components are (1, i exp(iφ)(½ + exp(iθ))) up to a common phase. Lower visibility averages two opposite beat phases.'),
    slider('time','Beat phase',fmt(360*t,1)+'°',0,100)+
    slider('visibility','Visibility ν',S.visibility+'%',0,100)+
    stats([['Density',fmt(rho)],['Radial',pm(jr)],['Latitude S/ρ',pm(z)]])+
    note(abs(jr)<1e-8?'No radial current at this phase':jr>0?'Outward current':'Inward current',
      'This field gives an oscillating current. Multiplying the spinor by a common unit phase leaves the displayed bilinears unchanged. A gradient of that phase may still matter to a derivative measurement.')+
    small('The separate assumptions needed to derive a force are given in the ring companion. Flow, phase, normal pressure and height are distinct observables.'))+
    halves(fig('Two radial phase links','17 candidates',a.plot,[['','Other carriers'],['g','Selected']],
       'Each axis wraps every turn. Overlapping points are ambiguous. These tests use candidate radial phases exp(2πi k r) in a fixed gauge.'),
      panel(title('How to count the missing turns','Coherent radial readings')+
       slider('carrier','Integer carrier k',pm(S.carrier,0),-8,8)+
       choose('az','Link lengths',[[1,'1/17 and 4/17 · optimal'],[2,'1/4 and 1/5 · reciprocal menu'],[3,'1/4 and 1/2 · aliased']])+
       stats([['First',pm(wrap(S.carrier*links[0]))],['Second',pm(wrap(S.carrier*links[1]))],['Min gap',fmt(a.gap,4)]])+
       note(a.gap>0?'Bound on error per link':'Some carriers coincide',a.gap>0?'For a unique nearest candidate in the wrapped maximum norm, errors in each reading must be strictly below '+fmt(a.gap/2,6)+' turns.':'A full or half turn alone cannot resolve the candidate list. Two links with a shared period can still leave a tie.',!a.gap)+
       small('This is a discrete radial-carrier test. The calibrated 2/11 spacing in Wave path addresses a different problem.')))+
    halves(panel(title('Four independent phases','256 multilinear coordinates')+
      table(['Available latitudes','Shared rank'],[81,146,179,188,189].map((v,i)=>[i===4?'5 or more':i+1,V?v:81]))+
      small('A common timing cannot span the full product. With independent endpoint timings and three azimuths per factor, rank is '+(V?'256 at positive visibility.':'81 because both endpoints coincide.'))),
      panel(title('Conditioning of the design','Optimal least eigenvalue')+
      stats([['One factor',fmt(lam,5)],['Four factors',exp(lam**4)]])+
      small('This is the smallest eigenvalue of a normalized information matrix. Low visibility weakens four-factor recovery very quickly, even before rank is lost. The bound assumes equal noise after normalization and independent choices across the four copies.')+
      note('Scope','The two endpoint times are separated by half a beat. The optimum here concerns timing and weights at a fixed visibility. It does not select a physical wavelength.')));
};
function jointGlyph(){
  let out='',active=0;
  for(let i of seq(256)){
    const [name,l,m,c]=D.joint[i],u=i%16,v=Math.floor(i/16),x=58+19.2*u,y=42+19.2*v,hit=c.some(Boolean);
    active+=Number(hit);
    const col=hit?[gold,'',jade,'',pink][l]:(m===0?'#8fb2b9':'#345e69');
    out+=rect(x-7.55,y-7.55,15.1,15.1,col,3,1);
    if(S.channel===i)out+=dot([x,y],10.7,'none',chalk,1.8);
  }
  for(let i=0;i<16;i+=3)out+=txt(32,46+19.2*i,16*i,'little')+txt(58+19.2*i,22,'+'+i,'little');
  out+=txt(205,369,active+' active columns of 256','major');
  return svg(411,385,out,'Two hundred and fifty-six coupled channels, coloured by degree where they meet the target');
}
pages.joint=()=>{
  const [name,l,m,c,imag]=D.joint[S.channel];
  const list=D.joint.flatMap(([name,l,m,a],j)=>!S.hits||a.some(Boolean)?[[j,'#'+j+'   ·   '+name+'   ·   ℓ '+l+'   ·   m '+pm(m,0)]]:[]);
  const basis=['(12)(34)','(13)(24)','(14)(23)','Alternating'];
  return layout(fig('Joint harmonic basis','4 × 4 × 4 × 4',jointGlyph(),
      [['g','ℓ = 0 · 14'],['','ℓ = 2 · 12'],['p','ℓ = 4 · 1']],
      'The lighter grey cells are the other 43 order-zero channels. Dark cells have nonzero order. Index each entry by the row offset plus the column number.'),
    flags('hits','Inspect channels',[[0,'All 256'],[1,'27 active']])+
    choose('channel','Basis column',list)+buttons([['earlier','← Previous'],['later','Next →']])+
    stats([['Degree',l],['Order',pm(m,0)],['Phase',imag?'i':'real']])+
    table(['Target coefficient','Value'],c.map((z,i)=>[basis[i],pm(z,6)+(imag&&z?' i':'')]))+
    note(c.some(Boolean)?'Visible to this projection':'Silent to this projection',
      'The values use one explicitly chosen local map B and the normalized coupled basis. They cannot determine whether this choice describes a physical correspondence.',!c.some(Boolean))+
    small('The four symbols record the successive coupling choices. N adds the scalar. +, = and − change the current degree by one, zero or minus one.'))+
    halves(panel(title('Which dimension is which?','Separate spaces')+
      table(['Quantity','Dimension'],[['Four independent wave factors',256],['Repeated identical direction',25],['Order-zero subspace',70],['Nonzero columns for this B',27],['Rational target in this example',4]])+
      small('A nonzero column contributes to one or more of the four coefficients. There are still only four independent output directions. The 27-column support refers to this particular basis and map.')),
      panel(title('Why the observer stops','No measured pairs')+
      small('Transport on the three layers constrains how an allowed map behaves. With only these constraints the linear space of equivariant maps has 12,870 parameters. No paired wave and geometric readings select one.')+
      note('A test that could change the conclusion','Acquire independent, calibrated outputs for matching inputs in a specified real or rational target basis. Use the retained rival maps to choose a reading on which they disagree. A synthetic map replay checks a decoder, while physical identification remains open.',true)))+
    details('What four coefficient triangles can encode',
      'At degree seven, four scalar triangles have 256 labels. The maximum rank compatible with the shared axial rotation is 154. Under a common full spatial rotation the upper bound is 73. The coupled four-factor space instead retains multiple copies of the same degree.'+
      table(['Degree','Copies','Coordinates'],D.bridge.degrees.map((n,l)=>[l,n,(2*l+1)*n])));
};
function stepChannel(delta){
  let i=S.channel;
  do{i=mod(i+delta,256)}while(S.hits&&!D.joint[i][3].some(Boolean));
  S.channel=i;
}
actions.earlier=()=>stepChannel(-1);
actions.later=()=>stepChannel(1);
