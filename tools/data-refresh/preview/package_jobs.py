"""Validate the class renders and write only static WebP files and their manifests."""
import argparse
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[2]
RECORDS=ROOT/'job-records-70d02.json'
LOADER=REPO/'atlas-data/job-models-70d02.js'
SOURCE='e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2'

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

def check_image(image,row):
    sha=hashlib.sha256(image.read_bytes()).hexdigest()
    assert sha==row['previewSha256'], image
    with Image.open(image) as im:
        assert im.format=='WEBP' and im.size==(512,512) and 'A' in im.getbands(),image
        alpha=im.getchannel('A')
        assert alpha.getextrema()==(0,255),image
        x,y,r,b=alpha.getbbox()
        assert min(x,y,512-r,512-b)>0 and max(r-x,b-y)>=385,image
        assert [x,y,r-1,b-1]==row['alphaBounds'],image

def main(work):
    ids=[j['id'] for j in read(ROOT.parent/'job-paths-70d02.json')]+['H0R1']
    assert len(ids)==len(set(ids))==38
    manifest=dict(mapSha256=SOURCE,teamColorSource=dict(slot=0,playerColorLine=97975,guildOverrideLine=47984),
                  form={'H0R1':dict(job='H00Q',ability='ARD1',field='Emeu:1:0')},renders={})
    if not work:
        expected=read(RECORDS)
    paths={}
    blobs={}
    for id in ids:
        row=read(work/(id+'.record.json')) if work else expected['renders'][id]
        assert row['id']==id and row['sequence'].lower().startswith('stand'),id
        assert not row['missingVisibleTextures'] and not row['unavailableTextureSlots'],id
        assert row['interval'][0]<=row['frame']<=row['interval'][1]
        assert 10<=row['leftOffset']<=15 and row['frontBaseline']+row['leftOffset']==row['camera']['yaw']
        assert all(g['reason']=='foot-level hero/team glow' for g in row['hiddenGeosets'])
        hashes={s['sha256'] for s in row['sources'].values()}
        assert row['modelSha256'] in hashes and all(a['modelSha256'] in hashes and a['geosets'] for a in row['attachments'])
        if work:
            for filename,source in row['sources'].items():
                assert hashlib.sha256((work/'source-assets'/filename).read_bytes()).hexdigest()==source['sha256']
        target='atlas-models/jobs/'+id+'-'+row['previewSha256'][:12]+'.webp'
        src=work/(id+'.webp') if work else REPO/target
        check_image(src,row)
        blobs[target]=src.read_bytes()
        paths[id]='./'+target
        manifest['renders'][id]=row
    assert len(set(paths.values()))==len(ids)
    assert len({r['previewSha256'] for r in manifest['renders'].values()})==len(ids)
    assert sum(len(r['attachments']) for r in manifest['renders'].values())==12
    scripts="""/* D02 job portraits, keyed by unit ID. The wolf rider is a form of H00Q. */
((db,paths)=>{
  if(db.meta.sha256!=='%s')throw Error('Unexpected map for class gallery');
  for(const job of db.jobs){
    if(!paths[job.id])throw Error('No class portrait for '+job.id);
    job.model=paths[job.id];
    if(job.id==='H00Q')job.riderModel=paths.H0R1;
  }
})(window.RODB,%s);
"""%(SOURCE,json.dumps(paths,indent=2))
    if work:
        (REPO/'atlas-models/jobs').mkdir(parents=True,exist_ok=True)
        for path,data in blobs.items():
            (REPO/path).write_bytes(data)
        LOADER.write_bytes(scripts.encode())
        RECORDS.write_bytes((json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode())
    else:
        assert expected==manifest
        assert LOADER.read_text('utf8')==scripts
    print(f'{len(paths)} images verified, {sum(map(len,blobs.values()))} bytes, loader {hashlib.sha256(scripts.encode()).hexdigest()[:12]}')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Checks require assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write-from',type=Path,help='Render output folder. Omit to verify committed assets only.')
    main(cli.parse_args().write_from)
