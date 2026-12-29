"use strict";
// Synthetic data from the separate contour experiment. For each phase
// rotation, remeasure the two candidate grids and the direct boundary.
function contourCount(z){
  if(z.some(p=>norm(p)<=1e-7))return null;
  let total=0;
  for(const [j,[x,y]] of z.entries()){
    const [u,v]=z[(j+1)%z.length];
    const step=atan2(x*v-y*u,x*u+y*v)/T;
    if(abs(step)>=.47)return null;
    total+=step;
  }
  return abs(total-round(total))<=1e-7?round(total):null;
}
function contourReading(){
  const {angle}=signState(),{contour,walkSense:d,grid9:k}=S,[a,b]=phase(angle);
  const place=z=>{
    const points=z.map(([x,y])=>[a*x-b*y,a*y+b*x]);
    return d===1?points:[points[0],...points.slice(1).reverse()];
  };
  const [circle,direct]=D.rings[contour].map(place);
  const grids=[8,4,2,1].map(step=>circle.filter((_,j)=>j%step===0));
  const counts=grids.map(contourCount), edge=contourCount(direct);
  const sign=counts[k]!==null&&counts[k]===counts[k+1]&&counts[k]===edge?Math.sign(edge):null;
  return {sign,counts,edge,direct,grids};
}
const showSign=x=>x===null?'Withheld':pm(x,0);
function contourBlock(record){
  const {counts,sign,edge,grids,direct}=record,{grid9:k}=S;
  const peak=max(...grids[3].concat(direct).map(norm));
  const plane=([x,y])=>[143+114*x/peak,139-114*y/peak];
  let draw=line([17,139],[269,139])+line([143,12],[143,265]);
  const rim=(z,c,w,opacity)=>{
    const p=z.map(plane);
    draw+=path([...p,p[0]],c,w,opacity);
  };
  rim(direct,pink,1.5,.91);
  rim(grids[k+1],gold,1.6,.96);
  rim(grids[k],jade,2.2,1);
  const pts=grids[k].map(plane);
  for(const p of pts)draw+=dot(p,2.9);
  let i=0;
  for(let j=1;j<pts.length;j++){
    if(norm(sub(pts[j],pts[(j+1)%pts.length]))>norm(sub(pts[i],pts[(i+1)%pts.length])))i=j;
  }
  draw+=arrow(pts[i],tween(pts[i],pts[(i+1)%pts.length],.66),chalk,2);
  draw+=dot([143,139],4.5,chalk,ink,1.6)+dot(pts[0],5.1,gold,ink,2);
  draw+=txt(143,289,'Start in gold  ·  centre in white','little');
  draw+=txt(299,30,'POINTS','little','start')+txt(459,30,'TURNS','little','end');
  for(let n=0;n<5;n++){
    const y=63+33*n, selected=n===k||n===k+1||n===4;
    const tint=selected?(n===4?'p':n===k?'t':'g'):'';
    if(selected)draw+=rect(290,y-21,178,28,'#244752',5);
    draw+=txt(301,y,n===4?'Edge':String(9*2**n),tint,'start');
    draw+=txt(457,y,showSign(n===4?edge:counts[n]),tint,'end');
  }
  draw+=line([292,225],[467,225])+txt(380,248,'WINDING','little')+txt(380,277,showSign(sign),'major '+(sign===null?'g':'t'));
  const plot=svg(475,303,draw,'Complex contour and its sampled winding counts. Winding is '+showSign(sign));
  return halves(fig('A separate closed contour','Orientation only',plot,
    [['','First grid'],['g','Refinement'],['p','Direct boundary']],
    'This is a synthetic contour from the earlier clock experiment. All three traces are enlarged by the same factor for display. The amplitude check uses the original readings.'),
    panel(title('Which way does the contour wind?','An independent orientation test')+
      choose('contour','Saved contour',[[24,'24 · Single turn'],[28,'28 · Needs a finer grid'],[10,'10 · Zero winding'],[1,'1 · Below the amplitude floor']])+
      flags('walkSense','Contour direction',[[1,'Original walk'],[-1,'Reverse walk']])+
      flags('grid9','Compare sample counts',[[0,'9 and 18'],[1,'18 and 36'],[2,'36 and 72']])+
      note(sign===null?'Winding withheld':sign===0?'Winding is zero':'Winding = '+showSign(sign),
        sign===null?(S.contour===1?'The signal is too small for a reliable direction. This is different from a measured zero.':'Two consecutive grids must agree with the direct boundary. Try 36 and 72 samples.'):
        sign===0?'The paths agree on zero turns around the origin. Reversing this walk keeps zero.':
          'Hold k = 2 and reverse the walk. Its winding changes sign. At k = 2 the field stays at −ψ. The geometry marker also stays fixed. A common phase rotates the contour without changing its winding.')+
      small('Withhold an estimate if any amplitude is at most 10⁻⁷ or any wrapped step reaches 0.47 turn. These checks describe sampled polygons. Extra loops between visits need a motion bound.')));
}
