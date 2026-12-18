"""Validate edition deltas against both JASS exports, then generate a small site overlay."""
from pathlib import Path
from difflib import SequenceMatcher
from nonitem import nonitem_refresh as refresh
from d02_events import enrich
import hashlib, json, re, sys

work, prior, c08 = map(Path,sys.argv[1:4])
read = lambda path: json.loads(path.read_text('utf8'))
base = read(prior)
sources = work/'map_extract'
load = lambda ext: {o['id']:o['fields'] for o in read(sources/('objects_'+ext+'.json'))['objects']}
assert base['meta']['sha256']=='0be2938f1e367bd8d560799d925694adda359421eecb08f77805dbb506683cf4'
version = 'Ro-Online 7.0d02'
assert read(sources/'extraction_provenance.json')['sourceMapSha256']=='e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2'
assert hashlib.sha256(c08.read_bytes()).hexdigest()=='49cdccc71973a8dac12fc4170ca5e5bf2f186c96c773669c15a21111482acdaf'
old=c08.read_text('utf8').replace("'h02B'","'hD01'").splitlines()
lines=(sources/'extracted/war3map.j').read_text('utf8').splitlines()

def functions(src):
    result={}
    for i,s in enumerate(src):
        if s.startswith('function '):
            name=s.split()[1]
            result[name]=(i+1,src[i:src.index('endfunction',i)+1])
    return result

before, after=functions(old),functions(lines)
pairs={}
for key,(i,block) in before.items():
    if key not in after:continue
    j,body=after[key]
    if block==body:
        pairs.update((i+k,j+k) for k in range(len(body)))
    else:
        for a,b,count in SequenceMatcher(None,block,body,autojunk=False).get_matching_blocks():
            pairs.update((i+a+k,j+b+k) for k in range(count))
assert all(old[i-1]==lines[j-1] for i,j in pairs.items())
ref=set()
def walk(data):
    if isinstance(data,list):
        for obj in data:walk(obj)
    if not isinstance(data,dict):return
    for key,value in data.items():
        if key in ['assets','sources','drops','mvpDropPools','recipes']:continue
        if key in ('line','colorLine','unitBindingLine','createUnitLine') and isinstance(value,int):ref.add(value)
        if key in ('lines','sourceLines') and isinstance(value,list):ref.update(v for v in value if isinstance(v,int))
        # helperLines refers to Blizzard.j, outside the map script.
        walk(value)
walk(base)
for i in sorted(ref-pairs.keys())[:25]:print('Unmapped',i,old[i-1][:130])
assert ref<=pairs.keys()
# Keep reviewed snippets only where the entire excerpt has an exact match.
ranges=[]
for i,j in sorted(pairs.items()):
    if ranges and ranges[-1][1]+1==i and ranges[-1][2]==j-i:ranges[-1][1]=i
    else:ranges.append([i,i,j-i])
print('matched',len(ref),'unique lines;',len(ranges),'intervals')
r=object.__new__(refresh.Refresh)
r.lines=lines
r.j='\n'.join(lines)
r.funcs={k:(i,'\n'.join(body)) for k,(i,body) in after.items()}
r.sources={}
r.audit={}
refresh.VERSION=version
regular=enrich(r.regular_drops(),lines)
mvp,pools=r.mvp_drops()
recipes=r.recipes()
print('regular',len(regular),'mvp',len(mvp),'pools',len(pools),'recipes',len(recipes))
print('before',len(base['drops']),len(base['mvpDropPools']),len(base['recipes']))

def dump(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def rename(v):return json.loads(dump(v).replace('c08-','d02-').replace('休閒模式','娛樂模式'))
assert len(regular+mvp)==501 and len(pools)==200 and len(recipes)==78
assert [a['result'] for a in base['recipes']]==[a['result'] for a in recipes]
for a,b in zip(base['recipes'],recipes):
    if a['result']!='I0DI':assert a['materials']==b['materials']
assert sum(1 for v in mvp if v['monster']=='O0NT' and v['item']=='I0N2' and v['rate']==100)==2
assert all(k in load('w3u')['nssn']['usei'].split(',') for k in ['I0NB','I0JH','I0I6','I0NP'])
# Preserve citations across identical blocks including the spaces between functions.
compact=[]
for lo,hi,shift in ranges:
    end=compact[-1][1] if compact else 0
    if compact and compact[-1][2]==shift and old[end:lo-1]==lines[end+shift:lo-1+shift]:
        compact[-1][1]=hi
    else:compact.append([lo,hi,shift])
print('compact',len(compact))
icons,icon_ids,terrain=read(work/'item-icons.json')
items=load('w3t')
patch={}
for id,v in items.items():
    if id in ['I031','I05G','I0NP'] or '克裡希納拳刃' in v.get('unam','') and id!='I0DJ':
        desc=refresh.clean(v['utub'])
        patch[id]={'descriptionOriginal':desc,'description':desc,'effect':desc.split('系列：')[0].strip(),
                   'gold':v['igol'],'priceFormula':f"{v['igol']:,} Zeny",'priceEquivalent':v['igol']}
        if id not in ['I031','I05G']:
            patch[id].update(name=re.sub(r'^\[[^\]]+\]','',v['unam']),rawName=v['unam'])
    if v.get('iico')==items['I0NO']['iico'] or id=='I0NP':
        patch.setdefault(id,{}).update(icon=icon_ids['I0NP' if id=='I0NP' else 'I0NO'],iconPath=v['iico'])
assert len(patch)==26,len(patch)
# References added in D02 only require the relevant item and rate statements.
refs={}
for record in regular+mvp+recipes:
    n=record['line']
    if record.get('event') or record.get('monster')=='O0NT' or record.get('result')=='I0DI':
        refs[str(n)]='\n'.join(f'{i}: {lines[i-1]}' for i in range(n-1,n+1+int(bool(record.get('event')))))
payload={'sources':refs,'ranges':compact,'art':icons,'terrain':terrain,'items':patch,'drops':rename(regular+mvp),'pools':rename(pools),'recipes':recipes}
script=Path(__file__).with_name('d02-overlay.js').read_text('utf8')
Path('atlas-data/update-70d02.js').write_text(script.replace('/* D02_DATA */null',dump(payload)),'utf8')
