/* RO ATLAS · 7.0d02 · generated with build_d02.py */
((d,patch)=>{
  'use strict';
  if(d.meta.sha256!=='0be2938f1e367bd8d560799d925694adda359421eecb08f77805dbb506683cf4'||d.areas.length!==40)
    throw Error('D02 needs the audited C08 catalog before geography');
  const number=n=>{
    const range=patch.ranges.find(([lo,hi])=>n>=lo&&n<=hi);
    return range?n+range[2]:null;
  };
  const keyLines=new Set(['line','colorLine','unitBindingLine','createUnitLine']);
  function migrate(row){
    if(!row||typeof row!=='object')return;
    for(const [key,value] of Object.entries(row)){
      if(key==='portraitSource'||key==='runtimeColorSource'&&row.portrait) {
        // Keep render provenance intact. Only map references move, not Blizzard.j.
        const color=key==='portraitSource'?value?.runtimeColorSource:value;
        if(color)for(const k of keyLines)if(typeof color[k]==='number')color[k]=number(color[k]);
        continue;
      }
      if(keyLines.has(key)&&typeof value==='number')row[key]=number(value);
      else if((key==='lines'||key==='sourceLines')&&Array.isArray(value))
        row[key]=value.map(n=>typeof n==='number'?number(n):n);
      else if(typeof value==='string')row[key]=value.replaceAll('7.0c08-v48','7.0d02').replaceAll('7.0c08','7.0d02')
        .replaceAll('休閒模式','娛樂模式').replaceAll("'h02B'","'hD01'").replaceAll('幻影刺殺拳刃','克裡希納拳刃');
      else migrate(value);
    }
  }
  for(const group of [d.monsters,d.regions,d.shops,d.items,d.sets,d.meta])migrate(group);
  const excerpts={};
  for(const [line,excerpt] of Object.entries(d.sources)){
    const target=number(+line);
    if(!target)continue;
    const revised=excerpt.split('\n').map(text=>text.replace(/^(\d+):/,(_,n)=>(number(+n)??'')+':')
      .replaceAll("'h02B'","'hD01'"));
    if(revised.every((s,i)=>/^\d+:/.test(s)&&(!i||parseInt(s)===parseInt(revised[i-1])+1)))
      excerpts[target]=revised.join('\n');
  }
  d.sources=Object.assign(excerpts,patch.sources);
  Object.assign(d.assets,patch.art);
  d.recipes=patch.recipes;
  d.mvpDropPools=patch.pools;
  d.drops=patch.drops;
  const byId=new Map(d.items.map(i=>[i.id,i]));
  // I01M shares the same native rst1 template and accessory category.
  const cuffs=JSON.parse(JSON.stringify(byId.get('I01M')));
  const shop=d.shops.find(s=>s.unit==='nssn');
  const offer={...shop.offers.find(o=>o.item==='I0NB'),soldItem:'I0NP',item:'I0NP',gold:50000,equivalent:50000,
    source:'war3map.w3t/I0NP igol/ilum + 未修改原生模板'};
  shop.items.push('I0NP');
  shop.menuItems.push('I0NP');
  shop.offers.push(offer);
  for(const item of d.items)for(const s of item.shopSources)if(s.unit===shop.unit)s.itemCount=shop.items.length;
  const {item,...sale}=offer;
  Object.assign(cuffs,{id:'I0NP',defenseValue:30,abilities:['AId3','A05M'],job:'刺客',jobTags:['刺客'],
    acquisitionKeywords:shop.name,buyPrice:{...byId.get('I0NB').buyPrice,gold:50000,equivalent:50000},
    shopSources:[{unit:shop.unit,name:shop.name,positions:shop.positions,itemCount:shop.items.length,
      ...sale,verificationStatus:'verified-sale-object'}]});
  d.items.push(cuffs);
  byId.set(cuffs.id,cuffs);
  for(const [id,fields] of Object.entries(patch.items)){
    const row=byId.get(id);
    Object.assign(row,fields);
    if(fields.iconPath)row.dataSources.icon=fields.iconPath;
  }
  // The item now has both a verified MVP pool and direct creation evidence.
  const voice=byId.get('rej6');
  voice.playerItem=true;
  delete voice.catalogHidden;
  delete voice.hiddenReason;
  for(const row of byId.get('I0EF').triggerSources){
    if(row.function==='Trig_Mvp_treasure_Item_ChillMode_Actions')
      row.note='娛樂模式的額外神秘箱子不包含不祥烏龜將軍與初代巴基力。符合條件時首次死亡必出，之後每次為 50%。';
  }
  for(const drop of d.drops){
    const item=byId.get(drop.item);
    if(item.availabilityStatus?.includes('未在已解析'))delete item.availabilityStatus;
  }
  const baseItems=d.items.filter(i=>!i.variant);
  d.meta.catalogHiddenItemCount=d.items.filter(i=>i.catalogHidden).length;
  for(const m of d.monsters){
    m.previewReferenceNote='沿用已核對模型的圖鑑預覽，原始渲染資訊保留於來源記錄。';
    m.modelChanged=false;
  }
  const counts={units:442,items:1180,abilities:1152};
  Object.assign(d.meta,{sha256:'e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2',
    worldMapSource:patch.terrain,rawCounts:counts,mapObjectCount:counts,file:'Ro-Online 7.0d02.w3x',
    generator:'D02 物件與觸發對照，沿用已核對的原生模板與模型預覽',
    dataRevision:'2026-12-18 · 轉職、技能、配方與掉落更新',modelPreviewRefreshCount:0,modelPreviewReusedCount:d.monsters.length,
    verifiedSections:['D02 職業、轉職流程和技能說明','一般及 MVP 掉落表','合成與鍛造材料','物品與商店異動','魔物主要數值與出沒點']});
  d.meta.notes[3]='核對 D02 的魔物數值、物品變動及技能說明。HP、ATK、DEF 不含戰鬥光環與臨時增益。';
  d.meta.notes[7]='召喚與戰鬥機制摘要沿用已比對的來源，並更新本版行號。仍未確認的生成入口、任務解鎖與套裝效果分別標註。';
  d.meta.notes[0]='依 Ro-Online 7.0d02 自訂地圖更新。沿用前版相同的物件基礎值、人工分區及模型預覽。';
  Object.assign(d.meta.coverage,{itemsTotal:d.items.length,itemsWithoutVariants:baseItems.length,catalogHiddenItems:d.meta.catalogHiddenItemCount,drops:d.drops.length,
    visibleItemsWithoutVariants:baseItems.filter(i=>!i.catalogHidden).length,itemIcons:d.items.length,uniqueAssets:Object.keys(d.assets).length});
})(window.RODB,/* D02_DATA */null);
