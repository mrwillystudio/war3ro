"""Render D02 inventory thumbnails and the class guide using user-supplied map/MPQ art."""
from pathlib import Path
import json,base64,hashlib,io,sys
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent/'extract'))
sys.path.insert(0,str(Path(__file__).parent/'preview'))
from mpq_read import Archive
from blp_decode import decode
work, game, native = map(Path,sys.argv[1:4])
def read(path):return json.loads(path.read_text('utf-8-sig'))
def obj(suffix):return {o['id']:o['fields'] for o in read(work/'map_extract'/('objects_'+suffix+'.json'))['objects']}
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
assert hashlib.sha256(game.read_bytes()).hexdigest()==read(work/'map_extract/extraction_provenance.json')['sourceMapSha256']
archives=[Archive(f) for f in [game,native/'War3Patch.mpq',native/'War3x.mpq',native/'war3.mpq']]
cache=work/'thumbnails'
cache.mkdir(exist_ok=True)
art={}
def icon(name):
    if not name:return None
    name=name.replace('/','\\')
    key='d02_'+hashlib.sha256(name.lower().encode()).hexdigest()[:14]
    if key not in art:
        for ar in archives:
            b=ar.read_file(name)
            if b:break
        if not b:
            print('No matching asset',name)
            return None
        src=cache/(key+'.blp')
        src.write_bytes(b)
        im=Image.fromarray(decode(src)).convert('RGBA')
        im.thumbnail((64,64),Image.Resampling.LANCZOS)
        dest=io.BytesIO()
        im.save(dest,'WEBP',quality=85,method=5)
        art[key]='data:image/webp;base64,'+base64.b64encode(dest.getvalue()).decode()
    return key
items=obj('w3t')
ids={k:icon(items[k]['iico']) for k in ['I0NP','I0NO']}
assert all(ids.values())
terrain=archives[0].read_file('war3mapMap.blp')
im=Image.open(io.BytesIO(terrain)).convert('RGB')
assert im.size==(256,256)
buf=io.BytesIO()
im.save(buf,format='WEBP',lossless=True,method=6)
art['worldmap']='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
terrain_source=dict(file='war3mapMap.blp',sourceSha256=hashlib.sha256(terrain).hexdigest(),
                    imageSha256=hashlib.sha256(buf.getvalue()).hexdigest(),size=list(im.size))
(work/'item-icons.json').write_text(js([art,ids,terrain_source]),'utf8')
art={}
units=obj('w3u')
if not (work/'job-skills.json').exists() or not (work/'job-paths.json').exists():sys.exit()
jobs=read(Path(__file__).with_name('job-paths-70d02.json'))
skills=read(work/'job-skills.json')
assert len(jobs)==len(skills)==37
for row in jobs:
    row['icon']=icon(units[row['id']].get('uico'))
    # The development-only helmet does not have an accessible source in D02.
    row['skills']=[s for s in skills[row['id']] if 'oven' not in s.get('gear',[])]
    for skill in row['skills']:
        skill['desc']='\n'.join(line for line in skill['desc'].splitlines() if '元靈繼承者' not in line)
        skill['icon']=icon(skill.get('icon'))
        assert skill['icon'], skill['id']
    assert row['icon'],row['id']
print('jobs',len(jobs),'skills',sum(len(x['skills']) for x in jobs),'icons',len(art))
out=Path('atlas-data')
(out/'jobs-70d02.js').write_text('/* D02 · 轉職與技能 */\nwindow.RODB.jobs='+js(jobs)+';\n','utf8')
(out/'job-icons-70d02.js').write_text('Object.assign(window.RODB.assets,'+js(art)+');\n','utf8')
