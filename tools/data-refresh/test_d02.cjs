'use strict';
const assert=require('node:assert/strict');
module.exports=async function checkD02(w,route,checks){
  const db=w.RODB,d=w.document;
  const q=s=>d.querySelector(s);
  const plan=require('./preview/render-plan-70d02.json');
  assert.equal(db.meta.modelPreviewRefreshCount,plan.renderCount);
  assert.equal(db.meta.modelPreviewReusedCount+plan.renderCount,db.monsters.length);
  for(const [id,{id:raw,...source}] of Object.entries(plan.renders)){
    const monster=db.monsters.find(m=>m.id===id);
    assert.equal(raw,id);
    assert.equal(db.assets[monster.portrait],'./atlas-models/70d02/'+id+'-'+source.previewSha256.slice(0,12)+'.webp');
    assert.deepEqual(JSON.parse(JSON.stringify(monster.portraitSource)),source,id);
  }
  checks.push('D02 monster preview assets, model hashes and transparency evidence');
  const jobIds=new Set(db.jobs.map(j=>j.id));
  const items=new Map(db.items.map(i=>[i.id,i]));
  const skills=db.jobs.flatMap(j=>j.skills);
  assert.equal(jobIds.size,37);
  assert.equal(db.jobs.filter(j=>j.hidden).length,17);
  assert.equal(skills.length,306);
  assert.equal(new Set(skills.map(a=>a.id)).size,265);
  for(const j of db.jobs){
    assert(j.steps.length&&j.skills.length&&j.lines.length);
    assert(j.from.every(k=>jobIds.has(k)&&k!==j.id));
    assert.equal(new Set(j.skills.map(s=>s.id)).size,j.skills.length);
    for(const row of [j,...j.skills]){
      assert(db.assets[row.icon].startsWith('data:image/webp;base64,'));
      assert(!/TRIGSTR_|\|[cr]|<[^>]+>/.test(row.name+(row.desc||'')));
      for(const id of row.items||row.gear||[])assert(items.get(id)?.playerItem&&!items.get(id).catalogHidden,id);
    }
  }
  const rates=db.drops.filter(r=>r.monster==='O0NT');
  assert.deepEqual(Array.from(rates,r=>[r.item,r.rate]),[['I0D0',100],['I0JY',25],['rdis',3],['I0N2',100],['I0N2',100]]);
  assert.equal(db.drops.length,501);
  for(const [name,n] of [['CHRISTMAS',9],['HALLOWEEN',10]]){
    const rows=db.drops.filter(r=>r.event===name);
    assert.equal(rows.length,n);
    assert(rows.every(r=>r.conditional&&r.conditionNote.includes('劇情事件')));
  }
  assert.equal(db.drops.filter(r=>r.requiredItem==='I06R'&&r.bonusRate>r.rate).length,5);
  assert(db.drops.every(r=>items.has(r.item)&&db.sources[r.line]));
  assert.equal(items.get('I0NP').buyPrice.gold,50000);
  assert.equal(items.get('I0NP').shopSources[0].unit,'nssn');
  assert(items.get('rej6').playerItem&&!items.get('rej6').catalogHidden);
  assert.deepEqual(Object.fromEntries(db.recipes.find(r=>r.result==='I0DI').materials.map(i=>[i.id,i.quantity])),{I05G:1,I0NP:1,I031:5,I03H:9});
  checks.push('D02 jobs, abilities, icons, ingredients, party drops, conditional rates and shops');
  await route('#jobs');
  assert.equal(d.querySelectorAll('.job-card').length,37);
  const urls=new Set();
  for(const j of db.jobs){
    const img=q('.job-card[data-job="'+j.id+'"] img.job-model');
    assert(img&&img.getAttribute('src')===j.model&&j.model.includes('/jobs/'+j.id+'-'),j.id);
    urls.add(j.model);
  }
  assert.equal(urls.size,37);
  q('.job-card[data-job="H00Q"] .job-preview').click();
  assert(q('#job-viewer[open]'));
  q('#model-variant .job-ride').click();
  assert(q('#model-canvas img').src.includes('/H0R1-'));
  q('#job-viewer [data-value="1"]').click();
  assert(q('#model-canvas img').src.includes('/E004-'));
  q('#job-viewer [data-action="job-viewer-close"]').click();
  assert(!q('#job-viewer[open]'));
  checks.push('Unique class previews, wolf rider and linked gallery');
  q('[data-action="job-filter"][data-value="隱藏分支"]').click();
  assert.equal(d.querySelectorAll('.job-card').length,17);
  await route('#jobs/j/HRK1');
  assert(q('.job-steps').textContent.includes('騎士長矛'));
  await route('#jobs/j/HRK1?tab=skill-ARKW');
  assert(q('.job-match h4').textContent.includes('幻象突刺'));
  await route('#jobs/j/O008?tab=skills');
  for(const name of ['火忍','水忍','風忍'])assert(q('.job-detail').textContent.includes(name));
  await route('#monsters/m/O0NT?tab=drops');
  assert(q('#detail .drop-list').textContent.includes('2 次獨立獎勵'));
  checks.push('job directory, class steps, skill deep links, elemental paths and D02 turtle rewards');
  await route('#world?p=workspace');
  const format='ROATLAS-world-corrections-v1',m=db.monsters.find(m=>m.id==='u00F'),p=m.placements[0];
  const restore=x=>{
    const key=JSON.stringify([m.id,p.line-3,x,p.y,0]);
    const rows=[{key,monsterId:m.id,monsterName:m.name,x,y:p.y,sourceLine:p.line-3,placementIndex:0,targetArea:'測試',
      source:{datasetSHA:'0be2938f1e367bd8d560799d925694adda359421eecb08f77805dbb506683cf4'}}];
    w.dispatchEvent(new w.StorageEvent('storage',{key:format,newValue:JSON.stringify({format,rows})}));
    return JSON.parse(q('.workspace-row').dataset.workspaceKey)[1];
  };
  assert.equal(restore(p.x),p.line);
  assert.equal(restore(p.x+1),p.line-3);
  w.dispatchEvent(new w.StorageEvent('storage',{key:format,newValue:null}));
  checks.push('migrate exact C08 corrections only, preserving unmatched records as stale');
};
