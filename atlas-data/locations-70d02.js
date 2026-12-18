/* RO ATLAS | 7.0d02-v63 geography. Apply after update-70d02, before building the UI indexes.
   The same 846 placements retain their coordinates and order. All JASS citations point to D02.
   See docs/locations-70c08.md for the historical zoning rationale. */
(() => {
  'use strict';
  const d = window.RODB;
  if (d.meta.sha256 !== 'e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2')
    throw Error('Review geography for this map revision before loading it');
  const zone = n => 'zone-' + n;
  const areas = new Map(d.areas.map(a => [a.id, a]));
  const monsters = new Map(d.monsters.map(m => [m.id, m]));
  const area = n => areas.get(zone(n));
  const rect = key => d.regions.find(r => r.key === 'gg_rct_' + key);
  const round = x => Math.round(x * 1000) / 1000;
  const bounds = d.meta.mapBounds;
  function box(x1, y1, x2, y2) {
    return [[x1,y1],[x2,y1],[x2,y2],[x1,y2]];
  }
  function terrainBox(key) {
    const r = rect(key);
    const x = v => round(100 * (v - bounds.x1) / (bounds.x2 - bounds.x1));
    const y = v => round(100 * (bounds.y2 - v) / (bounds.y2 - bounds.y1));
    return box(x(r.x1), y(r.y2), x(r.x2), y(r.y1));
  }
  function shape(n, id, points, primary = false) {
    const center = [0,1].map(i => round(points.reduce((sum,p) => sum+p[i],0)/points.length));
    return {id: zone(n)+'-'+id, points, center, primary, placements:0};
  }
  function addArea(n, name, points, source, levels) {
    const r = shape(n,'r1',points,true);
    const a = {id:zone(n),name,source,regionSource:source,mapRegions:[r],x:r.center[0],y:r.center[1]};
    if (levels) a.recommendedLevel = {min:levels[0],max:levels[1]};
    areas.set(a.id,a);
    d.areas.push(a);
  }
  addArea(41,'公會地下密穴',terrainBox('SocietyMonsterRegion'),'每輪隨機抽出一種魔物。第 15 輪另有狂暴蟻后。');
  addArea(42,'公會城區',terrainBox('SocietyRegion'),'MVP 劇情模式的公會事件範圍。');
  addArea(43,'野豬山區',box(50.6,36.8,61.6,53.1),'依傳送點 25 與附近的野豬群標示，野外邊界為概略範圍。',[5,35]);
  addArea(44,'荒廢山區',box(80.5,66.1,98.6,79.5),'依傳送點 22 與附近的樹精群標示，和愛爾貝塔野外相連。',[5,25]);

  addArea(45,'普隆德拉南門外',box(58.1,33.2,68.5,43.8),'依南門（D00H）與伊斯魯德傳送點之間的野外估計。');

  area(15).name='克雷斯特漢姆古城';

  // These ten raw positions were suppressed when their distant forest/town
  // tags were rejected. Match coordinates to this build, not old line numbers.
  const minos=monsters.get('otau');
  for (const [line,x,y] of [
    [3702,10769.4,10242.9],[3914,10387.6,10504.7],[3915,10076.9,10558.8],
    [3933,10068.9,9790],[3978,10951.4,10559.9],[4020,10963.4,9794.4],
    [4021,10259.8,9955.3],[4055,10638.9,10508.8],[4074,10248.2,10235.8],[4075,10765.9,9968.4]
  ]) {
    const original=minos.supersededPlacementSources.find(p=>p.x===x && p.y===y);
    if(!original)throw Error('Missing original Minorous position at L'+line);
    minos.placements.push({x,y,line,map:[...original.map],kind:'預放座標',area:zone(20),
      areaEvidence:'金字塔地下密室 · 南側傳送點 L42549、密室範圍 530'});
  }

  // JASS source lines, never array indices or translated names. Overlapping outlines
  // are a visual aid, not a lookup table. Keep the previous area for audit.
  const pins = new Map();
  for (const m of d.monsters) for (const p of m.placements) pins.set(p.line,{m,p});
  function move(to, ids, reason) {
    for (const [id,lines] of Object.entries(ids)) for (const line of lines) {
      const row = pins.get(line);
      if (!row || row.m.id !== id || row.p.previousArea) throw Error('Unexpected placement at L'+line);
      row.p.previousArea = row.p.area;
      row.p.area = zone(to);
      row.p.areaEvidence = reason;
      if ([1,16,18,31,43,44,45].includes(to)) row.p.approximateArea = true;
    }
  }
  move(5,{n003:[3795,3796,3797,3798,3799],n00R:[3720,3804,3806,3807,4184,4205]},'迷藏森林傳送路線 · I04C');
  move(22,{n01B:[4290,4292]},'沉沒之船傳送路線 · I01L');
  move(15,{nsth:[3570],e009:[3751,4398],u00K:[4406],u00J:[4611]},'古城同一通行區 · L56348');
  move(15,{n00Q:[3671,3672,3680,3681,3682,3687,3688],h01J:[3645,3673,4115,4116],nskg:[3767]},'古城墳場 · D024、L41085–41149');
  move(16,{n001:[3726,3894],e00F:[4105,4136,4327,4331,4501],n02C:[3555,3569,4009],
    n010:[4333,4337,4338,4332],n02K:[4334,4335,4336],
    u00B:[3996,4018,4048,4459],u00C:[3770,3998,4047]},'吉芬北側野外與通行區 · L50091、L56437');
  move(31,{n010:[4007,4017,4032,4011,4016],n000:[4010],n02K:[4013]},'艾爾帕蘭南側野外 · 鐘塔、礦坑入口附近');
  move(45,{n001:[3934,3936,3937,4034],e00F:[3719,3901,4045],n02C:[3686,3935],n003:[3723,3899],n02K:[3694]},'普隆德拉南門外 · D00H、L40503');
  move(2,{o000:[3652]},'獸人酋長活動範圍 · L8385、L73086');
  move(1,{n02K:[4212]},'哥布靈森林外的普隆德拉西側野外');
  move(43,{n01D:[3780,3781,3909,3913,3960,3992,4056,3725],n007:[3961,3962,3965,4042,4044,4280],
    ugrm:[3768,4036,4492],n003:[3724]},'野豬山區傳送點附近 · I02V、L40572');
  move(44,{n01C:[3756,3761,3839,3921,3932,3950,3951,3952,3976,3979,3984,4002,4471],
    e001:[3762,3765,3782,3793,3794,3811]},'荒廢山區傳送點附近 · I00B、L40563');
  move(18,{n002:[3967],ucsB:[3946,4547,4548],n01D:[3964],n02N:[3944,4113],
    hwt2:[4008,4037,4453,4549,4590,4591,4600]},'法老王活動範圍 · L8196、L73167');
  move(18,{nanc:[3982,4024,4030,4128,4172,4487,4488,4494],u00E:[3983],
    n01K:[4022],zhyd:[3887,3917,3926,4035,4493],O00I:[4213],
    u008:[3912,3931,3939,3966,3970,4463,4561]},'南側沙漠與皮里恩、艾勒梅斯活動區 · L8379、L8425、L56503');
  move(18,{ucsB:[3945,3972,4592],n02N:[3918,4412,4414],n01N:[3634],u00D:[4163,4164,4165],
    u005:[3920,4152,4153],ucs1:[4411],n002:[4001,4515],n01X:[3532,4277],
    n003:[4114,4500,4502],e005:[3919,3971,3991]},'夢羅克外圍與沙漠交界 · 野外分區參考');

  move(18,{u00F:[3598]},'沙漠南端傳送門通往獨立房間 · L43157–43180、L56503–56591');
  monsters.get('u00F').locationNote='從沙漠南端的傳送門進入獅鷲獸的房間。無限塔另有機會抽到牠。';

  // Trim old cross-map highlights. The original 40 area IDs and hand-drawn
  // polygons are retained in the baseline. Never derive a spawn from an outline.
  const regions = n => area(n).mapRegions;
  const omit = (n,id) => {area(n).mapRegions = regions(n).filter(r => r.id !== zone(n)+'-'+id);};
  const grave = regions(17).find(r => r.id === 'zone-17-r1');
  const cemetery = regions(15).find(r=>r.id==='zone-15-r2');
  area(15).mapRegions=[
    shape(15,'outer',box(30,0,39.8,11.9),true),
    shape(15,'church',grave.points),
    shape(15,'graveyard',cemetery.points),
    shape(15,'knights',box(29.7,89.2,39.3,100)),
    shape(15,'prison',box(19.17,89.57,28.9,100))
  ];
  omit(17,'r1');
  omit(17,'r3');
  regions(17)[0].primary = true;
  omit(24,'r3');
  const gryphon=shape(18,'gryphon',regions(24).find(r=>r.id==='zone-24-r2').points);
  gryphon.monsters=['u00F'];
  regions(18).push(gryphon);
  omit(24,'r2');
  regions(5).push(shape(5,'maze-west',box(80.2,.3,84.7,5.5)),shape(5,'maze-east',box(85.2,.3,89.7,5.5)));
  regions(22).push(shape(22,'bow',box(.4,27,2.1,29.7)));
  regions(22).push(shape(22,'cabin',box(14.5,31.7,18.2,35.5)));
  regions(20).push(shape(20,'seal',terrainBox('_______530')));
  omit(2,'r2');
  regions(2).push(shape(2,'orc',box(40.2,24.6,50.4,35.2)));
  area(31).mapRegions=[shape(31,'south',box(59,10.8,70.9,18.5),true)];
  area(31).regionSource='艾爾帕蘭鐘塔南側、礦坑入口附近的野外，邊界為概略範圍。';
  area(28).mapRegions=[shape(28,'city',box(69,31.2,83,43.3),true)];
  area(1).mapRegions=[shape(1,'city',box(49.2,19.9,68.6,37.8),true)];
  area(16).mapRegions=[shape(16,'north',[[40,0],[59,0],[59,9],[64,12],[62,19],[55,26],[40,26]],true)];
  area(10).mapRegions=[shape(10,'kobold',box(40.3,45.6,49.7,54.4),true)];
  area(11).mapRegions=[shape(11,'goblin',box(40.3,36.1,49.7,44.3),true)];
  regions(18).push(shape(18,'pharaoh',terrainBox('_______028')),
    shape(18,'south',box(40.6,80,70.2,90)),shape(18,'north',box(40.6,52.5,69,60.5)),
    shape(18,'east',box(75,59,80,76)));
  omit(5,'r8'); // Old forest spillover covered the mine and two towns.
  area(29).mapRegions=[shape(29,'island',box(68.7,43.7,83.2,58.8),true)];
  area(18).regionSource='沙漠與夢羅克野外相連。參考法老王、皮里恩和艾勒梅斯的活動範圍。';
  area(15).regionSource='由古城外圍進入修道院，再從地下公墓分往騎士團或地下監獄。分區名稱參考台服地名，路線依本版地圖整理。';
  area(20).regionSource='從夢羅克進入 F1。四角通往 F2，南側入口通往 B1。';

  // Keys are stable URL parameters. Section names follow the actual rooms
  // reachable through this map's portals, not the entire PC dungeon tree.
  function floor(n,key,name,regionId,source) {
    const a=area(n), r=regions(n).find(r=>r.id===a.id+'-'+regionId);
    r.floor=key;
    (a.floors??=[]).push({key,name,source});
    r.primary=a.floors.length===1;
  }
  floor(20,'F1','F1','r2','夢羅克入口。四角的傳送點通往 F2，南側通往 B1。');
  floor(20,'F2','F2','r1','由 F1 四角進入，俄塞里斯與護衛在這一層。');
  floor(20,'B1','B1','seal','由 F1 南側進入地下密室，狂暴米諾斯守在封印附近。');
  floor(15,'outer','古城外圍','outer','穿過城牆，從修道院大門進入室內。');
  floor(15,'church','修道院','church','連接古城外圍與地下公墓。破壞邪惡箱可召出瑞比歐。');
  floor(15,'graveyard','地下公墓','graveyard','黑暗之王所在的墓地。東側通往騎士團，西側通往地下監獄。');
  floor(15,'knights','騎士團','knights','從地下公墓東側進入，這裡有血腥騎士與深淵騎士。');
  floor(15,'prison','地下監獄','prison','從地下公墓西側進入，可找到腐屍戰俘與艾斯恩魔女。');
  area(28).regionSource='伊斯魯德島的城鎮範圍。往西的野外請看普隆德拉南門外。';
  area(17).regionSource='地下密穴與吉芬野外分開統計。部分魔物會在遊戲開始 180 秒後轉換。';
  area(38).regionSource='同一種魔物可出現在不同樓層。清單依生成規則分組，總數按魔物編號去重。';

  // Scripted appearances are separate from the fixed pin list, even when a
  // monster has both. Tower and guild draws share entries 1–15, never entry 16.
  const random = 'n00B n01Q e008 h00U nfbr u002 u000 n00E n02S n02T n02H e00A otau hgyr hkni';
  const bosses = 'hdhw n027 n00H o00R ndqn nlps uktg ngnw u00F ngir ufro nsll ncat hphx';
  const groups = new Map();
  function encounter(n, ids, label, evidence, floor) {
    const members = ids.split(' ');
    for (const id of members) {
      const m = monsters.get(id);
      (m.encounters ??= []).push({area:zone(n),label,evidence,floor});
    }
    if (!groups.has(n)) groups.set(n,[]);
    groups.get(n).push({name:label,displayName:label,monsters:members,source:'war3map.j '+evidence});
  }
  encounter(38, random, '一般樓層隨機池','L55368–55382、L58187–58195');
  encounter(38, bosses, '樓層 BOSS 隨機池','L55384–55397、L58206–58214');
  encounter(38, 'nsll', '單側每 5 層固定 BOSS','L58129、L58208');
  encounter(38, 'Uanb nrwm nbzd nbwm ngrd', '一般模式 · 雙路合計 10 層','L58102–58115、L58362–58400');
  encounter(38, 'Nfir hphx', '一般模式 · 雙路合計 15 層','L58168–58175、L58463–58482');
  encounter(41, random+' nhea','每輪隨機抽一種','L55368–55383、L55757–55780');
  encounter(41, 'n02U','第 15 輪追加','L55740、L55762');
  encounter(42, 'n02U n02T','MVP 劇情 · 30 分鐘事件','L37032–37045');
  encounter(8,'UKrk','2F 深邃祭壇召喚','L72032、L72999–73012');
  encounter(8,'n00B','2F 海底事件','L37256–37257');
  encounter(8,'nmyr','2F 破壞物件後出現','L58748–58749、L73310、L73360');
  encounter(21,'Udth','鐘塔召喚，之後隨階段轉場','L64310–64340、L71706');
  encounter(29,'OKP1','限時事件 · 四個範圍隨機擇一','L36929–36966');
  encounter(19,'nbda','限時事件','L37382–37383');
  encounter(14,'uskm','2F 限時事件','L37271–37272');
  encounter(17,'ugar','180 秒後由吸血蝙蝠轉換','L36614–36649、L36669');
  encounter(17,'h01J','180 秒後由毒蘑菇轉換','L36621–36654、L36669');
  encounter(17,'e009','180 秒後由波波利轉換','L36628–36659、L36669');
  encounter(27,'n02S','冰暴騎士事件','L61051–61081');
  encounter(15,'nsqa','三道劍印守印者','L50182–50199、L50265–50269','outer');
  encounter(15,'Harf','三道劍印解封','L50182–50199、L50311–50313','outer');
  encounter(15,'ncat','破壞邪惡箱後出現','L58764、L73317','church');
  encounter(15,'unec','黑暗之王以 A02D 召喚','L3864（召喚者）','graveyard');
  encounter(20,'e00A','夢魘古埃及王召喚','L59991、L60297','F1');
  encounter(20,'otau','密室重生','L55366、L55678–55708','B1');
  encounter(20,'o00F','MVP 劇情事件','L37346–37347','F1');
  encounter(20,'Ucrl','MVP 劇情模式 60 分鐘事件','L37335–37337','F1');
  encounter(20,'Ucrl','一般模式解封或娛樂模式定時出現','L8143、L60541–60542','B1');
  encounter(20,'UNMR','強化神器解封','L60385','F1');
  encounter(33,'o00F','夢羅克周圍限時事件','L37364–37372');
  encounter(18,'Uwar','遊戲開始 360 秒後現身','L36691–36693、L55340–55342');
  // The quest names 妙勒尼山脈, while its sealed unit is inside the kobold room.
  // Preserve the named location and describe the approach without adding a pin.
  encounter(24,'Opgh','任務指引為吉芬妙勒尼山脈，封印在犬妖所在的房間（836.4, -2070.7）','L7412、L55313、L59038');

  // The Halloween boxes are sent to these cities. The spawn follows the
  // destroyed box, so never project its initial position as a monster pin.
  for (const n of [16,1,12,28,33,30,31,32]) {
    encounter(n,'Nklj','萬聖派對 · 在驚喜箱被擊破處召喚','L49969–49977、L50091–50154、L52574–52586');
    if(n!==32) encounter(n,'uplg ndtp','萬聖派對 · 驚喜箱的隨機結果','L50091–50139、L52589–52592');
  }
  area(32).regionSource='萬聖派對事件中，朱諾的驚喜箱晚於其他城市出現。';
  area(32).mapRegions=[shape(32,'city',terrainBox('City_Juno_Area'),true)];
  regions(31).push(shape(31,'city',box(60,0,71,10)));
  regions(12).push(shape(12,'city',box(84.9,44.7,97.9,53.2)));

  // The following floors occupy disconnected rooms. Split only these known
  // placements, never unrelated monsters on the same side of the world map.
  function room(n,p) {
    const [x,y]=p.map;
    if(n===2)return x<10?'洞窟':x<20?'西區':'東區';
    if(n===8||n===23)return x<29.5?'F1':'F2';
    if(n===14)return x<19?'F1':'F2';
    if(n===15){
      if(p.y>0)return 'outer';
      if(p.y < -15000)return p.x < -4608?'prison':'knights';
      return p.x < -4608?'church':'graveyard';
    }
    if(n===20)return p.x>0?'B1':p.x < -9000?'F2':'F1';
    if(n===22)return x>13&&y<31?'F2':'F1';
    return '';
  }
  const conversions = {ucs2:'紅蝙蝠',ucrm:'夢魘',n003:'幽靈劍士'};
  for (const m of d.monsters) {
    const fixed = new Set();
    for (const p of m.placements) {
      const a = areas.get(p.area);
      p.areaName = a.name;
      const floor = room(Number(a.id.slice(5)),p);
      if(floor)p.floor = floor;
      fixed.add(a.id);
      if (a.id === zone(17) && conversions[m.id])
        p.changeNote = '180 秒後轉為'+conversions[m.id];
    }
    // Keep manually confirmed area-only records, excluding the stale Izlude
    // association for Phoenix. Tower memberships are rebuilt from the script.
    const explicit = m.placements.length ? [] : m.zones.filter(z => z !== zone(38) && m.id !== 'hphx');
    m.zones = [...new Set([...fixed,...explicit,...(m.encounters||[]).map(e=>e.area)])];
  }
  // Resolve floor rosters by rawcode. Never use display names as foreign keys.
  const supplement = {
    'zone-22':{F1:['nskg'],F2:['nfgo']},
    'zone-3':{'主要區域':['n01X']},'zone-5':{'主要區域':['n003']},
    'zone-9':{'主要區域':['nwen']},
    'zone-8':{F2:['UKrk','n00B','nmyr']},'zone-14':{F2:['uskm','O00U']},
    'zone-23':{F2:['O0NT','n0DK']}
  };
  const inside = ([x,y],points) => {
    let yes=false;
    for(let i=0,j=points.length-1;i<points.length;j=i++) {
      const [ax,ay]=points[i], [bx,by]=points[j];
      if ((ay>y)!==(by>y) && x<(bx-ax)*(y-ay)/(by-ay)+ax) yes=!yes;
    }
    return yes;
  };
  // A few outline edges were traced just inside a room's outermost pins.
  // Extend only the nearest edge, and only within 1.5% of this map. Never
  // assign a point by polygon, or merge distant islands into a single hull.
  function coverEdge(a, [x,y]) {
    if (a.mapRegions.some(r=>inside([x,y],r.points)))return;
    let best=1.5, edge;
    for(const {points} of a.mapRegions) for(let i=0;i<points.length;i++){
      const [ax,ay]=points[i], [bx,by]=points[(i+1)%points.length];
      const dx=bx-ax,dy=by-ay;
      const t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)));
      const rx=x-ax-t*dx, ry=y-ay-t*dy, distance=Math.hypot(rx,ry);
      if(distance<best){best=distance;edge={points,i,rx,ry};}
    }
    if(edge&&best>0){
      const {points,i,rx,ry}=edge;
      points.splice(i+1,0,[round(x+.2*rx/best),round(y+.2*ry/best)]);
    }
  }
  for (const a of d.areas) {
    const n = Number(a.id.slice(5));
    const members = d.monsters.filter(m=>m.zones.includes(a.id));
    const visible = members.filter(m=>!m.catalogHidden);
    const placements = visible.flatMap(m=>m.placements.filter(p=>p.area===a.id));
    if (a.regionSource?.includes('RO PC')) a.regionSource=placements.length?
      '依本版地圖的通行區、傳送點和預放座標整理。':'目前只收錄地區資料，尚無可確認的預放點。';
    for (const p of placements) coverEdge(a,p.map);
    a.monsters = members.map(m=>m.id);
    a.visibleMonsters = visible.map(m=>m.id);
    a.gradeCounts = {};
    for (const m of visible) a.gradeCounts[m.grade]=(a.gradeCounts[m.grade]||0)+1;
    a.count = placements.length;
    for (const r of a.mapRegions) {
      r.placements=placements.filter(p=>inside(p.map,r.points)).length;
      if(r.monsters)r.monsters=r.monsters.filter(id=>a.visibleMonsters.includes(id));
    }
    const points = placements.length ? placements.map(p=>p.map) : a.mapRegions.flatMap(r=>r.points);
    if (points.length) {
      const xs=points.map(p=>p[0]), ys=points.map(p=>p[1]);
      a.bounds=[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)];
      const primary=a.mapRegions.find(r=>r.primary);
      if (primary) [a.x,a.y]=primary.center;
    }
    const levels=visible.map(m=>m.level).filter(Number.isFinite);
    a.levelRange = levels.length ? [Math.min(...levels),Math.max(...levels)] : null;
    if(a.floors){
      a.subregions=a.floors.map(({key,name,source})=>{
        const ids=visible.filter(m=>m.placements.some(p=>p.area===a.id&&p.floor===key)||
          m.encounters?.some(e=>e.area===a.id&&e.floor===key)).map(m=>m.id);
        const r=a.mapRegions.find(r=>r.floor===key);
        r.monsters=ids;
        return {key,name,source,monsters:ids,monsterNames:ids.map(id=>monsters.get(id).name)};
      });
      continue;
    }
    const sections = [38,41,42].includes(n) ? groups.get(n) : (a.subregions||[]).filter(s=>s.name!=='其他出沒');
    a.subregions = sections.map(s=>{
      const ids = [...new Set([...s.monsters,...(supplement[a.id]?.[s.name]||[])])].filter(id=>a.visibleMonsters.includes(id));
      return {...s,monsters:ids,monsterNames:ids.map(id=>monsters.get(id).name)};
    }).filter(s=>s.monsters.length);
    if (a.subregions.length) {
      const listed = new Set(a.subregions.flatMap(s=>s.monsters));
      const rest = visible.filter(m=>!listed.has(m.id));
      if (rest.length) a.subregions.push({name:'其他出沒',monsters:rest.map(m=>m.id),monsterNames:rest.map(m=>m.name)});
    }
  }
  // Leave the original data bundle and the remaining area's IDs intact.
  const retired=new Set([zone(35),zone(36),zone(37)]);
  d.areas=d.areas.filter(a=>!retired.has(a.id)||a.monsters.length);
})();
