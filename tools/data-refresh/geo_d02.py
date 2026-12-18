"""Verify and regenerate RO ATLAS's C08 to D02 geography overlay.

Requires Python 3.10+, Node.js, trusted atlas-data scripts from the C08 release,
the C08 JASS/pathing pair and the D02 extraction with its provenance JSON.
Run python geo_d02.py --help for override paths. Writes only the two
generated files in --out, never a map, repository script, or draft database.
"""
import argparse
import collections
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

if not __debug__:
    raise SystemExit("Run with assertions enabled, without python -O")

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', type=Path, default=here.parents[1],
                    help='C08 RO ATLAS repository containing atlas-data, including the C08 update and locations')
parser.add_argument('--c08-jass', type=Path, required=True)
parser.add_argument('--c08-wpm', type=Path, required=True)
parser.add_argument('--extract', type=Path, required=True,
                    help='D02 extraction containing extraction_provenance.json and extracted/war3map.{j,wpm}')
parser.add_argument('--d02-update', type=Path,
                    help='Optionally test the actual D02 update over the C08 catalog base. Default emulates verified line shifts on C08.')
parser.add_argument('--out', type=Path, required=True)
args=parser.parse_args()
repo=args.repo
oldf=args.c08_jass
newf=args.extract/'extracted/war3map.j'
js_file=args.out/'locations-70d02.js'
report_file=args.out/'changes-d02-geo.json'
args.out.mkdir(parents=True,exist_ok=True)
node_loader=r"""
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path'), assert = require('node:assert/strict');
const [repo, oldUpdate, oldGeo, newGeo, newUpdate, sha] = process.argv.slice(1);
const base = path.join(repo, 'atlas-data');
const ctx = {__atlasParts: []};
ctx.window=ctx;
vm.createContext(ctx);
function run(file) { vm.runInContext(fs.readFileSync(file, 'utf8'),ctx,{filename:file}); }
for (const f of fs.readdirSync(base).filter(x=>/^part-\d+\.js$/.test(x)).sort()) run(path.join(base,f));
ctx.RODB=JSON.parse(ctx.__atlasParts.join(''));
delete ctx.__atlasParts;
for (const f of ['model-previews-v11.js', 'model-previews-lowkey.js', 'map-corrections-r85.js',
                 'update-70b07.js','model-previews-front-70b07.js']) run(path.join(base,f));

function project(d) {
  return {
    meta:{sha256:d.meta.sha256},
    monsters:Array.from(d.monsters,({id,placements,encounters,zones})=>({id,placements,encounters,zones})),
    regions:d.regions,areas:Array.from(d.areas,({id,name,visibleMonsters,floors,count,mapRegions})=>
      ({id,name,visibleMonsters,floors,count,mapRegions}))
  };
}
function verifyBase() {
  assert.equal(ctx.RODB.areas.length,40);
  assert.equal(ctx.RODB.monsters.flatMap(m=>m.placements).length,836);
}
if (!newGeo || !newUpdate) {
  run(oldUpdate);
  verifyBase();
  if (newGeo) {
    ctx.RODB.meta.sha256=sha;
    for(const m of ctx.RODB.monsters) for(const p of m.placements) p.line+=3;
    for(const r of ctx.RODB.regions) r.line+=52;
  }
} else {
  run(oldUpdate);
  verifyBase();
  run(newUpdate);
  verifyBase();
}
run(newGeo || oldGeo);
process.stdout.write(JSON.stringify(project(ctx.RODB)));
"""
def load_geo(d02=False):
    root=repo/'atlas-data'
    options=[str(js_file),str(args.d02_update or ''),manifest['sourceMapSha256']] if d02 else []
    result=subprocess.run(['node','-e',node_loader,str(repo),str(root/'update-70c08.js'),
                           str(root/'locations-70c08.js'),*options],check=True,stdout=subprocess.PIPE)
    return json.loads(result.stdout)
old=['']+oldf.read_text('utf8').splitlines()
new=['']+newf.read_text('utf8').splitlines()
data=load_geo()
M={m['id']:m for m in data['monsters']}
def pins(lines):
 result=collections.defaultdict(list)
 for i,l in enumerate(lines):
  c=re.search(r"CreateUnit\(\s*[^,]+,\s*'([^']+)',\s*(-?[0-9.]+),\s*(-?[0-9.]+)",l)
  if c: result[(c[1],float(c[2]),float(c[3]))].append(i)
 return result
pold=pins(old); pnew=pins(new)
def functions(lines):
 f={}
 for i,l in enumerate(lines):
  if l.startswith('function '): fn=l.split(' ')[1];start=i
  elif l.startswith('endfunction'): f[fn]=(start,i,lines[start:i+1])
 return f
fo=functions(old); fn=functions(new)
layer=(repo/'atlas-data/locations-70c08.js').read_text('utf8')

linemap={}
for k,(a,b,ol) in fo.items():
 if k not in fn: continue
 c,d,nl=fn[k]
 if ol==nl: linemap.update({i:i-a+c for i in range(a,b+1)})
 else:
  for i,j,lenb in difflib.SequenceMatcher(None,ol,nl,autojunk=False).get_matching_blocks():
   linemap.update({t:t-a-i+c+j for t in range(a+i,a+i+lenb)})

sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((args.extract/'extraction_provenance.json').read_text('utf-8-sig'))
assert sha(oldf)=='49cdccc71973a8dac12fc4170ca5e5bf2f186c96c773669c15a21111482acdaf'
assert sha(newf)=='05b958545909eac8bc1fb89b1d3b181112571b4dfdd4e268fb6febdb07e41061'
assert manifest['sourceMapName']=='Ro-Online 7.0d02-v63.w3x'
assert data['meta']['sha256'] in layer
assert sha(newf.with_suffix('.wpm'))==sha(args.c08_wpm)
assert fo['CreateRegions'][2]==fn['CreateRegions'][2]
assert len(data['regions'])==369
for r in data['regions']:
 i=r['line']
 assert linemap[i]-i==52 and old[i]==new[linemap[i]] and r['key'] in old[i]
 assert tuple(float(num.strip()) for num in old[i].split('Rect(')[1].split(')')[0].split(','))==tuple(r[k] for k in ['x1','y1','x2','y2'])
fixed={}
for m in M.values():
 for p in m['placements']:
  key=(m['id'],p['x'],p['y'])
  assert p['line'] not in fixed
  fixed[p['line']]=(m['id'],p)
  assert p['line'] in pold[key] and p['line']+3 in pnew[key]
  assert old[p['line']]==new[linemap[p['line']]] and linemap[p['line']]==p['line']+3
assert len(fixed)==846
cited=set()
citations=[]
def evidence(match):
 a,b=match.groups()
 i,j=int(a),int(b or a)
 assert old[i:j+1]==new[linemap[i]:linemap[j]+1]
 assert j-i==linemap[j]-linemap[i]
 cited.update(range(i,j+1))
 output='L'+str(linemap[i])+('–'+str(linemap[j]) if b else '')
 citations.append((match.group(0),output))
 return output
out=re.sub(r'L(\d+)(?:–(\d+))?',evidence,layer)
assert len(citations)==77
assert len(cited)==712
moved=[]
def migrate_move(m):
 uid,numbers=m.groups()
 migrated=[]
 for i in map(int,numbers.split(',')):
  assert fixed[i][0]==uid and fixed[i][1].get('previousArea')
  moved.append(i)
  migrated.append(str(linemap[i]))
 return uid+':['+','.join(migrated)+']'
out=re.sub(r'([0-9a-zA-Z]{4}):\[([0-9]{4}(?:,[0-9]{4})*)\]',migrate_move,out)
assert len(moved)==len(set(moved))==174
assert set(moved)=={i for i,(uid,p) in fixed.items() if p.get('previousArea')}
restored=[]
def migrate_minos(m):
 i,x,y=m.groups()
 uid,p=fixed[int(i)]
 assert uid=='otau' and p['floor']=='B1' and p['x']==float(x) and p['y']==float(y)
 restored.append(linemap[int(i)])
 return '['+str(linemap[int(i)])+','+x+','+y+']'
out=re.sub(r'\[(\d{4}),([0-9]+\.[0-9]+),([0-9.]+)\]',migrate_minos,out)
assert len(restored)==10
out=out.replace('7.0c08 geography. Apply after update-70c08','7.0d02-v63 geography. Apply after update-70d02')
out=out.replace('Keep original placement order, coordinates and line numbers for saved workspace drafts.','The same 846 placements retain their coordinates and order. All JASS citations point to D02.')
out=out.replace('Sources and limits: docs/locations-70c08.md.', 'See docs/locations-70c08.md for the historical zoning rationale.')
out=out.replace('一般模式解封或休閒模式定時出現','一般模式解封或娛樂模式定時出現')
out=out.replace(data['meta']['sha256'],manifest['sourceMapSha256'])
assert manifest['sourceMapSha256'] in out
js_file.write_text(out,encoding='utf-8',newline='\n')
diffPins=lambda x,y:[{'id':k[0],'x':k[1],'y':k[2],'line':i} for k in sorted(x.keys()-y.keys()) for i in x[k]]
report={
 'source':manifest['sourceMapName'],'sha256':manifest['sourceMapSha256'],
 'oldJass':sha(oldf),'newJass':sha(newf),'unchangedPathingSha256':sha(newf.with_suffix('.wpm')),
 'publicPlacements':len(fixed),'positionAndRawcodeMatches':len(fixed),'publicLineOffset':3,
 'manuallyReassigned':len(moved),'pyramidB1Lines':restored,
 'unchangedRegions':len(data['regions']),'regionLineOffset':52,
 'occurrencesOfJassEvidence':len(citations),'distinctLinesInVerifiedRanges':len(cited),
 'oldToNewEvidence':dict(citations),
 'otherPreplacedUnitDifferences':{'c08':diffPins(pold,pnew),'d02':diffPins(pnew,pold)},
 'notes':[
   '以 D02-v63 的 JASS 逐點比對 ID、X、Y 和完整預放指令。所引用地區、傳送、生成與事件範圍的腳本內容逐行相同。保留原有分區，更新全部引用行號。',
   '地形通行檔逐位元相同。相連野外仍為概略界線，本次未在遊戲中逐點走訪。',
   '保留金字塔 F1、F2、B1 與古城五個區域。獅鷲獸固定點在沙漠南端的獨立房，風魔巫師僅列斐揚地下洞窟 2F 事件。移除三個空區後共 42 區。',
   '其餘固定 CreateUnit 座標變化只涉及四個被移動的中立英雄及新增 HRK1，均不屬公開野怪。',
   '烏龜將軍掉落改動見 D02 L53898–53918、L55188–55265。測試用函式 Trig_TEST_NB_NpcBoss_Actions 與公開魔物固定座標分開。'
 ],
 'floors':{a['name']:{f['name']:sum(p.get('area')==a['id'] and p.get('floor')==f['key'] for _,p in fixed.values()) for f in a['floors']} for a in data['areas'] if a.get('floors')}
}

d2=load_geo(True)
assert d2['meta']['sha256']==manifest['sourceMapSha256']
assert data['areas']==d2['areas'], 'Area, floor, highlight, or visibility changed'
assert len(d2['regions'])==len(data['regions'])
old_regions={r['key']:r for r in data['regions']}
for r in d2['regions']:
    prior=old_regions[r['key']]
    assert r['line']==linemap[prior['line']] and all(r[k]==prior[k] for k in ('id','x1','y1','x2','y2'))
monsters={m['id']:m for m in d2['monsters']}
assert monsters.keys()==M.keys()
def mapped_string(s):
    return re.sub(r'L\d+(?:–\d+)?',lambda g:report['oldToNewEvidence'].get(g[0],g[0]),s)
for uid,m in monsters.items():
    assert m['zones']==M[uid]['zones'],uid
    old_pins=M[uid]['placements']
    assert len(m['placements'])==len(old_pins),uid
    for i,p in enumerate(m['placements']):
        prev=old_pins[i]
        assert p['line']==linemap[prev['line']],(uid,p)
        for field in ('x','y','map','area','areaName','previousArea','floor','approximateArea'):
            assert p.get(field)==prev.get(field),(uid,field,p)
        assert p.get('areaEvidence','')==mapped_string(prev.get('areaEvidence',''))
    expected=[dict(e,evidence=mapped_string(e['evidence']),label=e['label'].replace('休閒模式','娛樂模式')) for e in M[uid].get('encounters',[])]
    assert m.get('encounters',[])==expected,uid
assert monsters['uskm']['zones']==['zone-14']
assert monsters['u00F']['zones']==['zone-18','zone-38']
assert monsters['u00F']['placements'][0]['line']==3598
assert len(d2['areas'])==42 and not any(a['id'] in ['zone-35','zone-36','zone-37'] for a in d2['areas'])
report['encounters']=sum(len(m.get('encounters',[])) for m in monsters.values())
report['geographyRuntimeTest']='actual D02 update' if args.d02_update else 'C08 fixture with verified D02 SHA and line numbers'
report['regenerate']='python -X utf8 geo_d02.py --repo <C08-repo> --c08-jass <C08-war3map.j> --c08-wpm <C08-war3map.wpm> --extract <D02-map_extract> --out <directory> [--d02-update <update-70d02.js>]'

report_file.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print({k:v for k,v in report.items() if k not in ['oldToNewEvidence','notes','otherPreplacedUnitDifferences']})
