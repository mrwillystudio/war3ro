'use strict';
const assert = require('node:assert/strict');

// Run against the same HTML, loader and event handlers as test_dom.cjs.
module.exports = async function checkLocations(w,route,checks) {
  const d=w.document, db=w.RODB;
  const M=new Map(db.monsters.map(m=>[m.id,m]));
  const A=new Map(db.areas.map(a=>[a.id,a]));
  const q=s=>d.querySelector(s), all=s=>Array.from(d.querySelectorAll(s));
  const pins=allSelector=>all(allSelector+' .map-point');
  const field=(name,value)=>{
    const select=q('[data-filter="'+name+'"]');
    select.value=value;
    assert.equal(select.value,value);
    select.dispatchEvent(new w.Event('change',{bubbles:true}));
  };
  const inside=([x,y],polygon)=>{
    let crossings=0;
    polygon.forEach(([x0,y0],i)=>{
      const [x1,y1]=polygon[(i+1)%polygon.length];
      if((y0>y)!==(y1>y) && x<x0+(y-y0)*(x1-x0)/(y1-y0))crossings++;
    });
    return crossings%2;
  };
  const lines=new Set();
  for(const m of db.monsters){
    assert.equal(m.zones.length,new Set(m.zones).size,m.id);
    for(const z of m.zones)assert(A.has(z),m.id+' '+z);
    for(const p of m.placements){
      assert(!lines.has(p.line),'duplicate L'+p.line);
      lines.add(p.line);
      const a=A.get(p.area);
      assert(m.zones.includes(p.area),m.id);
      assert.equal(p.areaName,a.name);
      assert(a.mapRegions.some(r=>inside(p.map,r.points)),'outside highlight L'+p.line);
      const b=db.meta.mapBounds;
      assert(Math.abs(p.map[0]-100*(p.x-b.x1)/(b.x2-b.x1))<.00051);
      assert(Math.abs(p.map[1]-100*(b.y2-p.y)/(b.y2-b.y1))<.00051);
    }
  }
  assert.equal(lines.size,846);
  assert.equal(A.size,42);
  for(const n of [35,36,37])assert(!A.has('zone-'+n));
  assert.deepEqual([...M.get('uskm').zones],['zone-14']);
  assert.deepEqual([...M.get('u00F').zones],['zone-18','zone-38']);
  assert.equal(M.get('u00F').placements[0].area,'zone-18');
  assert.equal(A.get('zone-38').visibleMonsters.length,35);
  assert.equal(A.get('zone-41').visibleMonsters.length,17);
  assert(!M.get('nhea').zones.includes('zone-38'));
  assert.deepEqual([...M.get('hphx').zones],['zone-38']);
  for(const [id,z] of Object.entries({n00R:5,n01B:22,O003:5,UKrk:8,Udth:21,OKP1:29,O0NT:23,n0DK:23})){
    assert.deepEqual([...M.get(id).zones],['zone-'+z],id);
  }
  assert(M.get('n00E').placements.every(p=>p.area==='zone-40'));
  assert(M.get('otau').zones.includes('zone-20'));
  assert.deepEqual(Array.from(M.get('otau').placements,p=>p.line),[3699,3911,3912,3930,3975,4017,4018,4052,4071,4072]);
  assert(M.get('otau').placements.every(p=>p.area==='zone-20'&&p.floor==='B1'));
  assert.equal(M.get('u008').zones.includes('zone-1'),false);
  checks.push('7.0c08 coordinates, manual corrections, event pools and area names');

  await route('#world');
  assert.equal(pins('#world-map').length,lines.size);
  for(const a of A.values()){
    const ids=Array.from(M.values()).filter(m=>!m.catalogHidden&&m.zones.includes(a.id)).map(m=>m.id);
    const points=ids.flatMap(id=>M.get(id).placements.filter(p=>p.area===a.id));
    assert.deepEqual(new Set(a.visibleMonsters),new Set(ids),a.name);
    assert.equal(a.count,points.length,a.name);
    assert.equal(Object.values(a.gradeCounts).reduce((acc,v)=>acc+v,0),ids.length,a.name);
    field('worldArea',a.id);
    assert.equal(pins('#world-map').length,a.count,a.name);
    for(const b of pins('#world-map')){
      const p=M.get(b.dataset.id).placements[b.dataset.placement];
      assert.equal(p.area,a.id);
      assert(b.title.includes(a.name));
    }
    for(const s of ['.world-side','.region-index-focus']){
      const buttons=all(s+' .area-monster-chip');
      assert.deepEqual(new Set(buttons.map(b=>b.dataset.id)),new Set(ids),a.name);
      assert(buttons.every(b=>b.textContent.includes(M.get(b.dataset.id).name)));
    }
  }
  checks.push('all area filters, counts, pin identities, sidebar and directory');
  const rooms={
    'zone-20':{F1:[15,'u006 n008 o00F e00A Ucrl UNMR'],F2:[19,'n01R nnsu n01Q O00J'],B1:[10,'otau Ucrl']},
    'zone-15':{outer:[17,'u00J e009 u00K nsth hkni nsqa Harf'],church:[12,'n00Q h01J ncat nskg'],
      graveyard:[9,'n00Q nbal unec Ubal'],knights:[12,'e009 nsth hkni ufro'],prison:[13,'n01O ndqn']}
  };
  for(const [zone,floors] of Object.entries(rooms)){
    field('worldArea',zone);
    assert.equal(all('#world-map polygon').length,Object.keys(floors).length);
    for(const [floor,[count,ids]] of Object.entries(floors)){
      q('button[data-action="world-floor"][data-value="'+floor+'"]').click();
      assert.equal(w.location.hash,'#world?area='+zone+'&floor='+floor);
      assert.equal(all('#world-map polygon').length,1);
      assert.equal(pins('#world-map').length,count);
      const a=A.get(zone),r=a.mapRegions.find(r=>r.floor===floor);
      assert.equal(r.placements,count);
      const name=a.subregions.find(s=>s.key===floor).name;
      for(const b of pins('#world-map')){
        const p=M.get(b.dataset.id).placements[b.dataset.placement];
        assert.equal(p.floor,floor);
        assert(inside(p.map,r.points));
        assert(b.title.includes(name));
      }
      for(const selector of ['.world-side','.region-index-focus']){
        const buttons=all(selector+' .area-monster-chip');
        assert.deepEqual(new Set(buttons.map(b=>b.dataset.id)),new Set(ids.split(' ')),floor);
        for(const b of buttons){
          const n=M.get(b.dataset.id).placements.filter(p=>p.area===zone&&p.floor===floor).length;
          assert.equal(b.querySelector('small').textContent,n?n+' 點':'條件',b.dataset.id+' '+floor);
        }
      }
    }
  }
  await route('#world?area=zone-15&floor=church&monster=n00Q');
  assert.equal(pins('#world-map').length,7);
  q('button[data-action="world-floor"][data-value="graveyard"]').click();
  assert.equal(pins('#world-map').length,2);
  q('button[data-action="world-floor"][data-value="knights"]').click();
  assert.equal(q('[data-filter="worldMonster"]').value,'all');
  assert.equal(pins('#world-map').length,12);
  await route('#world?area=zone-20&floor=bad');
  assert.equal(pins('#world-map').length,44);
  await route('#world?area=zone-35');
  assert.equal(w.location.hash,'#world');
  assert.equal(pins('#world-map').length,846);
  checks.push('Pyramid and Glast Heim room rosters, conditional events, share links and retired zones');
  field('worldArea','zone-2');
  assert(!q('.world-side').textContent.includes('烏龜將軍'));
  assert.deepEqual(all('.world-side [data-id="n019"] small').map(e=>e.textContent),['5 點','2 點']);
  field('worldArea','zone-23');
  assert.deepEqual(all('.world-side [data-id="n012"] small').map(e=>e.textContent),['8 點','2 點']);
  field('worldMonster','n001');
  assert.equal(q('[data-filter="worldArea"]').value,'all');
  assert.equal(pins('#world-map').length,28);
  field('worldArea','zone-29');
  assert.equal(pins('#world-map').length,6);
  assert(!q('.world-side').textContent.includes('天使波利'));
  field('worldMonster','OKP1');
  assert.equal(pins('#world-map').length,0);
  assert(q('.world-side').textContent.includes('限時事件'));
  checks.push('floor counts, compatible filters and conditional-only selection');

  for(const m of M.values()){
    if(m.catalogHidden)continue;
    await route('#monsters/m/'+m.id);
    q('#detail [data-action="detail-tab"][data-value="map"]').click();
    assert.equal(pins('#detail').length,m.placements.length,m.id);
    const source=q('#detail .detail-pane').textContent;
    for(const p of m.placements)assert(source.includes('('+p.x+', '+p.y+') · war3map.j L'+p.line),m.id);
    const rows=all('#detail .spawn-row');
    assert.deepEqual(new Set(rows.map(r=>r.dataset.area)),new Set(m.zones),m.id);
    for(const z of m.zones){
      const floors=A.get(z).subregions.filter(s=>s.key&&s.monsters.includes(m.id));
      const links=rows.filter(r=>r.dataset.area===z);
      assert.equal(links.length,floors.length||1,m.id);
      for(const s of floors)assert(links.some(r=>r.dataset.floor===s.key&&r.textContent.includes(s.name)));
    }
    assert(!q('#detail .map-shop-point'));
  }
  checks.push('all visible monster detail maps and source rows');
  await route('#monsters/m/Ucrl');
  q('#detail [data-action="detail-tab"][data-value="map"]').click();
  q('#detail .spawn-row[data-floor="B1"]').click();
  await new Promise(resolve=>setTimeout(resolve,50));
  assert.equal(w.location.hash,'#world?area=zone-20&floor=B1&monster=Ucrl');
  assert.equal(pins('#world-map').length,0);
  assert(q('.world-selection').textContent.includes('一般模式解封'));
  assert(!q('.world-selection').textContent.includes('劇情模式'));
  await route('#monsters/m/n001');
  q('#detail [data-action="detail-tab"][data-value="map"]').click();
  q('#detail .spawn-row[data-area="zone-29"]').click();
  await new Promise(resolve=>setTimeout(resolve,50));
  assert.equal(pins('#world-map').length,6);
  assert.equal(q('[data-filter="worldMonster"]').value,'n001');
  q('.world-selection .text-link').click();
  assert.equal(pins('#world-map').length,28);
  assert.equal(w.location.hash,'#world?monster=n001');
  await route('#world?monster=n00R');
  assert.equal(pins('#world-map').length,6);
  assert(pins('#world-map').every(el=>el.title.includes('迷藏森林')));
  await route('#world?area=zone-38');
  assert.equal(pins('#world-map').length,0);
  assert(q('.world-side').textContent.includes('三頭龍'));
  checks.push('detail links, shared monster and shared area views');
};
