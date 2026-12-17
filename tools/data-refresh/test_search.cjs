'use strict';
const assert=require('node:assert/strict');

module.exports=async function checkSearch(w,route,checks){
  const d=w.document;
  const q=s=>d.querySelector(s);
  const rows=()=>Array.from(d.querySelectorAll('#search-results [data-search-result]'));
  const input=q('#global-input');
  const key=(key,options={})=>input.dispatchEvent(new w.KeyboardEvent('keydown',{bubbles:true,cancelable:true,key,...options}));
  const search=value=>{
    if(!q('#search-dialog[open]'))q('#search-open').click();
    input.value=value;
    input.dispatchEvent(new w.Event('input',{bubbles:true}));
    return rows()[0];
  };
  const wait=()=>new Promise(r=>setTimeout(r,75));

  await route('#monsters');
  assert.equal(search('短劍').dataset.type,'i');
  assert.equal(rows()[0].querySelector('b').textContent,'短劍');
  key('Enter',{isComposing:true});
  assert(q('#search-dialog[open]'),'IME candidate confirmation must not open a record');
  assert.equal(search('I06F').dataset.id,'I06F');
  assert.equal(search('蟲蛹卡片').querySelector('b').textContent,'蟲蛹卡片');
  search('狂暴米諾斯');
  assert.deepEqual(new Set(rows().slice(0,2).map(b=>b.dataset.id)),new Set(['otau','o00F']));
  assert.equal(search('草帽 合成').dataset.tab,'craft');
  assert.equal(search('短劍 來源').dataset.tab,'sources');
  assert.equal(search('獅鷲獸 地圖').dataset.tab,'map');
  search('斗篷');
  assert(rows().length>1);
  key('ArrowUp');
  assert(rows().at(-1).classList.contains('keyboard-active'));
  const previous=rows().length;
  q('[data-find-more]').click();
  assert(rows().length>previous);
  q('[data-find-kind="i"]').click();
  assert(rows().every(row=>row.dataset.type==='i'));
  search('<b>no such item</b>');
  assert(!q('.find-empty b b'));
  assert(q('.find-empty').textContent.includes('<b>'));
  checks.push('exact cross-category ranking, intent, IME, keyboard, categories and escaped queries');

  assert.equal(search('古城 監獄').getAttribute('href'),'#world?area=zone-15&floor=prison');
  key('Enter');
  await wait();
  assert.equal(d.querySelectorAll('#world-map .map-point').length,13);
  assert.equal(search('金字塔 B1').getAttribute('href'),'#world?area=zone-20&floor=B1');
  search('波利 掉落');
  key('Enter');
  await wait();
  assert.equal(w.location.hash,'#world/m/n001?tab=drops');
  assert(q('#detail[open] .drop-list'));
  q('#detail [data-action="detail-tab"][data-value="map"]').click();
  assert.equal(w.location.hash,'#world/m/n001?tab=map');
  q('#detail [data-action="detail-close"]').click();
  await wait();
  assert.equal(search('').dataset.id,'n001');
  q('[data-find-clear]').click();
  assert(!q('[data-find-clear]'));
  assert.equal(w.localStorage.getItem('ROATLAS-recent-pages-v1'),null);
  q('[data-action="search-close"]').click();
  checks.push('shared floor and detail links, direct drops, recent pages and clear history');

  await route('#monsters');
  const compare=q('.monster-card .compare-add');
  compare.click();
  assert.equal(compare.getAttribute('aria-pressed'),'true');
  q('[data-action="compare-clear"]').click();
  assert.equal(compare.getAttribute('aria-pressed'),'false');
  assert(q('.monster-card [data-tab="map"]')&&q('.monster-card [data-tab="drops"]'));
  q('.extra-filters summary').click();
  for(const [name,value] of [['min','50'],['max','70']]){
    const field=q('[data-filter="'+name+'"]');
    field.value=value;
    field.dispatchEvent(new w.Event('input',{bubbles:true}));
    await new Promise(resolve=>setTimeout(resolve,240));
  }
  const levels=Array.from(d.querySelectorAll('.monster-card .level'),el=>Number(el.textContent.replace('Lv. ','')));
  assert(levels.length>0&&levels.every(l=>l>=50&&l<=70));
  q('#catalog [data-action="reset"]').click();
  checks.push('comparison state, direct card links and independent min/max level inputs');
};
