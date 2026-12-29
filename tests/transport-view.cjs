// Optional browser smoke tests. Requires local Playwright and a Chromium build.
// PLAYWRIGHT_CHANNEL can select a system installation (for example msedge).
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');

async function test(){
  const root=pathToFileURL(path.resolve(__dirname,'../docs/transport/index.html')).href;
  const browser=await chromium.launch({
    headless:true,channel:process.env.PLAYWRIGHT_CHANNEL||undefined,
    args:['--disable-background-networking','--mute-audio']
  });
  const faults=[];
  try{
    const p=await browser.newPage({viewport:{width:1366,height:925}});
    p.setDefaultTimeout(4000);
    p.on('pageerror',e=>faults.push(e.message));
    p.on('console',m=>{if(m.type()==='error')faults.push(m.text())});
    p.on('request',r=>{if(!r.url().startsWith('file:'))faults.push(r.url())});
    await p.goto(root);
    const tabs=await p.locator('nav a').evaluateAll(nodes=>nodes.map(n=>n.hash.slice(1)));
    assert.equal(tabs.length,11);
    const click=id=>p.locator('#'+id).click();
    const tab=async k=>{
      await p.goto(root+'#'+k);
      await p.locator('nav a[aria-current][href="#'+k+'"]').waitFor();
    };
    const content=async s=>assert((await p.locator('#body').innerText()).includes(s),s);
    for(const width of [1366,820,390,320]){
      await p.setViewportSize({width,height:900});
      for(const k of tabs){
        await tab(k);
        const info=await p.evaluate(()=>{
          const ns=[...document.querySelectorAll('[id]')];
          return {overflow:document.documentElement.scrollWidth>innerWidth,
            bad:/NaN|Infinity|undefined/.test(document.querySelector('#body').innerHTML),
            collisions:ns.length-new Set(ns.map(n=>n.id)).size,
            drawings:document.querySelectorAll('figure svg').length};
        });
        assert(!info.overflow&&!info.bad&&!info.collisions&&info.drawings>0, k+width+JSON.stringify(info));
      }
    }
    await p.setViewportSize({width:1250,height:940});
    await tab('sign');await content('36 PHASE POSITIONS');
    await click('a-resetSign');await click('a-backward');await content('1 · −');
    await click('a-advance');await content('0 · +');await click('a-advance');await content('+1.000');
    await click('b-quarter-2');await content('1 · −');await content('Winding = +1');
    await click('b-walkSense--1');await content('Winding = −1');await content('1 · −');
    await click('b-walkSense-1');await p.selectOption('#f-contour','28');
    await content('Winding withheld');await click('b-grid9-2');await content('Winding = +1');
    await p.selectOption('#f-contour','10');await content('Winding is zero');
    await p.selectOption('#f-contour','1');await content('Winding withheld');
    await p.selectOption('#f-contour','24');await click('b-grid9-0');
    await p.locator('#f-wind').press('End');await content('4,2');
    await content('Both directions agree');await content('Reading 3 of 4');
    await click('b-arm-0');await content('Direction unresolved');await content('Unknown');
    await click('b-quarter-3');await content('Direction unresolved');
    await click('b-arm-1');await content('forward step');
    await click('b-sense--1');await content('reverse step');
    const addresses=await p.evaluate(()=>{
      const seen=new Set();
      const saved={...S};
      for(let j=0;j<9;j++)for(let m=0;m<4;m++)
        for(let w=0;w<=4;w++)for(const d of [1,-1]){
          Object.assign(S,{clock:j,quarter:m,wind:w,sense:d,arm:1});
          const a=signState(), c=quarterPulse(), slot=(4+d*m)%4;
          if(a.station!==j||a.bit!==m%2||a.negative!==Math.floor(slot/2))return 0;
          if(Math.abs(c.x-[1,0,-1,0][slot])>2e-13||Math.abs(c.y-[0,1,0,-1][slot])>2e-13)return 0;
          S.arm=0;
          const blind=quarterPulse();
          if(blind.x!==null||blind.y!==null||blind.intensities.some(n=>n!==1))return 0;
          seen.add(a.u);
        }
      Object.assign(S,saved);
      return seen.size;
    });
    assert.equal(addresses,36);
    const guardCases=await p.evaluate(()=>{
      const saved={...S};let total=0;
      for(const [n,item] of Object.entries(D.contours)){
        for(const d of [-1,1])for(let grid=0;grid<3;grid++)for(let j=0;j<9;j++)
          for(let m=0;m<4;m++)for(const s of [-1,1]){
            Object.assign(S,{contour:Number(n),walkSense:d,grid9:grid,clock:j,quarter:m,sense:s});
            const a=contourReading(), orient=x=>x===null?null:x*d;
            if(a.edge!==orient(item.edge)||a.sign!==orient(item.sign[grid])||
              a.counts.some((x,i)=>x!==orient(item.counts[i])))return -1;
            total++;
          }
      }
      Object.assign(S,saved);
      return total;
    });
    assert.equal(guardCases,1728);
    await tab('fibres');
    await content('−160.00°');await content('25');await content('−3');
    await click('b-windLift-rival');await content('17');
    await click('b-charge-1');await content('signs connect');
    await click('b-other-base');await content('One invisible');
    await click('a-edit');await content('4 / 99');
    await click('b-route-tri');await click('a-last');await content('45 / 45');
    await click('b-route-kag');await click('a-mark');
    await tab('paths');await content('2200');await content('−142.00°');
    await click('b-medium-light');await content('545.08 THz');
    await click('b-hand-2');
    const gap=await p.evaluate(()=>{
      const current=waveData();
      S.hand=0;
      const start=waveData();
      return [norm(sub(current.a,start.a)),norm(zadd(current.q,start.q))];
    });
    assert(Math.max(...gap)<1e-12);
    await click('a-half');await content('equations coincide');
    await click('a-split');await content('2.000');
    await click('a-cell');await p.locator('#a-centre').waitFor();await content('pure degree');
    await click('a-centre');await content('38.07');
    await tab('levels');await content('+0.7500');await click('b-side--1');
    await content('−0.7500');await click('a-origin');await content('+0.4444');
    await p.selectOption('#f-profile','2');await content('68 / 81');
    await click('a-best');await content('1.85');
    await tab('triangle');await content('11.958');
    await click('b-shape-0');await content('1.609');
    await click('b-rad-50');await content('−17.56');
    await click('b-projection-1');await content('Disc view');
    await tab('resonance');await content('0.04956');
    for(let i=0;i<7;i++)await p.selectOption('#f-trial',String(i));
    await click('b-component-1');await content('Axial');
    await tab('masking');await click('b-count-18');await content('2.0000');
    await click('b-n-2');await content('every angle');
    await click('b-polarity--1');await content('2.0000');
    await p.selectOption('#f-mix','3');await content('3.135');
    await tab('lift');await content('0.2353');
    await p.locator('#f-visibility').press('Home');await content('both endpoints');
    await tab('joint');await click('b-hits-1');
    assert.equal(await p.locator('#f-channel option').count(),27);
    await click('a-later');await click('a-earlier');
    // Carry an order in both directions without changing its clock station.
    await tab('harmonics');
    await p.selectOption('#f-u','0');await p.selectOption('#f-v','2');
    await click('a-toDomains');await p.locator('#a-demo9').waitFor();
    assert.equal(await p.evaluate(()=>S.mode9),-2);
    await click('a-toHarmonics');await p.locator('#a-centre').waitFor();
    assert.equal(await p.evaluate(()=>S.cell),2);
    await tab('paths');await click('a-pathDomains');await p.locator('#a-demo9').waitFor();
    assert(await p.evaluate(()=>S.mode9===pathState().m&&S.line9===1));
    await click('a-demo9');await click('b-layer--1');await content('Observed −9');
    await click('b-probe9-5');await content('order-5 probe');
    await click('b-line9-2');await content('The observer used a second gap');
    await p.selectOption('#f-test9','1');await click('b-rad-50');await content('Geometry unresolved');
    await content('0.40279');
    await click('b-layer-1');await content('Geometry unresolved');
    await p.selectOption('#f-test9','0');await click('b-probe9-7');await content('Observed +9');
    await click('b-layer-0');await content('Observed 9');
    await p.selectOption('#f-test9','2');await content('Geometry unresolved');
    await p.selectOption('#f-test9','0');await click('b-probe9-0');await content('Geometry unresolved');
    await click('b-probe9-8');await click('b-arm-0');await content('Geometry unresolved');
    await click('b-arm-1');await p.locator('#f-balance').press('End');await content('Return absent');
    await content('Geometry unresolved');await click('a-demo9');await click('b-layer-1');
    await click('a-sample9');await click('a-toHarmonics');await p.locator('#a-centre').waitFor();
    assert.equal(await p.evaluate(()=>S.cell),63);
    await tab('domains');
    const runs=await p.evaluate(()=>{
      const saved={...S},seen=new Set(),freq=[0,0];let count=0;
      for(const layer of [-1,0,1])for(const clock of seq(9))for(const quarter of seq(4)){
        Object.assign(S,{layer,clock,quarter});
        seen.add(tag9(layer)+'/'+signState().u);
      }
      if(seen.size!==108||new Set([-1,0,1].map(tag9)).size!==3)return -1;
      if(identify9(null,7,0)!==null||identify9(-.411,7,.45)!==null||
         identify9(1,0,0)!==null||identify9(1,7,NaN)!==null)return -2;
      for(const medium of ['light','sound'])for(const layer of [-1,0,1])
        for(const rad of [45,50])for(const reverse of [0,1])for(const quarter of seq(4))
          for(const probe9 of [5,6,7,8])for(const line9 of [1,2,3,4]){
            Object.assign(S,{medium,layer,rad,reverse,quarter,probe9,line9});
            const r=observe9(),q=Math.min(probe9,7);
            const re=layer===0?1:(layer<0?(rad===50?319:400):400);
            let arg=0;
            for(const step of [1,2,6]){
              const t=step*2*Math.PI/9;
              arg+=2*Math.atan2(81*layer*Math.sin(t),re+81*layer*Math.cos(t));
            }
            if(r.conclusion!==['−9','9','+9'][1+layer]||r.m!==q||
               r.sites!==q+9||r.native>1e-10||Math.abs(norm(r.a)-.5)>1e-10||
               Math.abs(r.x-Math.cos(q*arg))>1e-10)return -3;
            if(r.retry!==(line9%2===0))return -4;
            const base=medium==='light'?299792458/550e-9:1000;
            if(Math.abs(rate9()/base-line9)>1e-10)return -5;
            freq[medium==='light'?1:0]++;
            count++;
          }
      if(freq[0]!==freq[1])return -6;
      for(let m=-8;m<=8;m++)for(let j=-8;j<=8;j++){
        const a=Math.abs(m),n=a?Math.max(a,9-a):0;
        const points=baseAngles9.concat(other9(n)), row=points.map(t=>phase(t*j));
        const est=m<0?extract9(row.map(([x,y])=>[x,-y]),a):extract9(row,a);
        if(Math.abs(est[0]-Number(m===j))+Math.abs(est[1])>1e-10)return -7;
      }
      Object.assign(S,saved);
      return count;
    });
    assert.equal(runs,1536);
    await p.locator('#body a[href="#forecast"]').click();
    await p.waitForURL(root+'#forecast');
    await content('All 51 rotations agree');
    assert(await p.locator('#forecasts').evaluate(n=>n.getBoundingClientRect().top<innerHeight/2));
    for(const [v,expected] of [[1,'Prediction withheld'],[2,'9 / 51'],[3,'43 / 51'],[0,'51 / 51']]){
      await p.selectOption('#f-check9',String(v));await content(expected);
    }
    const pf=await p.evaluate(()=>{
      const st={...S};let checked=0;
      for(const layer of [-1,0,1])for(const rad of [45,50])for(const reverse of [0,1])
        for(const medium of ['sound','light'])for(const quarter of [0,1,2,3])
          for(const check9 of [0,1,2,3]){
            Object.assign(S,{layer,rad,reverse,medium,quarter,check9});
            const r=predictTurns9();
            if(r.hits!==[51,null,9,43][check9])return -1;
            for(const t of r.trials){
              const visible=check9===0||(check9===2&&t.m%5===0)||
                (check9===3&&(t.n!==3||t.m%2===0));
              if((t.err!==null&&t.err<1e-7)!==visible)return -2;
            }
            checked++;
          }
      S.check9=0;S.arm=0;
      if(predictTurns9().est!==null)return -3;
      S.arm=1;S.balance=100;
      if(predictTurns9().est!==null)return -4;
      Object.assign(S,st);
      return checked;
    });
    assert.equal(pf,384);
    // Check the complete radial rank table, all 146 visits and all
    // inter-branch contrasts against identities independent of the markup.
    const ok=await p.evaluate(()=>{
      const ranks=D.shelves.every((r,j)=>gains(height(j/20)).reduce(
          (n,x,l)=>n+(abs(x)>1e-11?2*l+1:0),0)===r);
      let count=0;
      for(const k of ['tri','kag'])for(const {a,b} of paired(k,true)){
        if(abs((a[0]-a[1])-(b[0]-b[1]))>1e-12)return false;
        count++;
      }
      return count===146&&ranks;
    });
    assert(ok);
    const {fileURLToPath}=require('node:url');
    const fs=require('node:fs');
    const checkFiles=async()=>{
      const refs=await p.locator('a[href]').evaluateAll(a=>a.map(x=>x.href));
      for(const href of refs){
        assert(href.startsWith('file:'),href);
        const next=new URL(href);
        assert(fs.existsSync(fileURLToPath(next)),href);
        if(next.pathname.endsWith(".pdf")&&next.hash){assert.equal(next.hash,"#page=27");continue}
        if(next.hash)assert([...tabs,'reading','forecast'].includes(next.hash.slice(1)),href);
      }
    };
    for(const view of tabs){await tab(view);await checkFiles()}
    await p.locator('a[href="guide.html"]').click();
    for(const width of [1366,820,390,320]){
      await p.setViewportSize({width,height:900});
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'guide '+width);
    }
    assert.equal(await p.locator('a[href$=".pdf"]').count(),3);
    assert.equal(await p.locator('a[href$=".json"]').count(),3);
    const numbers=JSON.parse(fs.readFileSync(fileURLToPath(new URL('files/lean.json',root)),'utf8'));
    const copy=await p.locator('main').innerText();
    assert(copy.includes(String(numbers.accepted))&&copy.includes(String(numbers.denied)));
    await checkFiles();
    await p.locator('a.brand').click();
    await p.locator('nav a[aria-current][href="#sign"]').waitFor();
    await p.goto(root+'#forecast');
    await p.reload();
    await p.locator('#f-check9').waitFor();
    await content('All 51 rotations agree');
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    await p.selectOption('#f-check9','3');await content('43 / 51');
    assert.deepEqual(faults,[]);
    console.log('Eleven local views · 1,536 chart decisions · 384 prediction trials · four widths · 146 visits · 51 depths · 1,728 contour comparisons · controls passed.');
  }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1});
