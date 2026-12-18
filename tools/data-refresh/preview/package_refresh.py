"""Package only the verified D02 monster rerenders. Keep the C08 catalog intact."""
from pathlib import Path
import argparse
import hashlib
import json

from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
LOADER = REPO / 'atlas-data/monster-models-70d02.js'


def package(work):
    plan = json.loads((ROOT / 'render-plan-70d02.json').read_text('utf8'))
    assert plan['rendererVersion'] == 2 and len(plan['renders']) == plan['renderCount']
    updates = {}
    images = {}
    for sid, row in plan['renders'].items():
        assert row['id'] == sid and row['mapSha256'] == plan['sourceMapSha256']
        digest = row['previewSha256']
        target = REPO / 'atlas-models/70d02' / f'{sid}-{digest[:12]}.webp'
        src = work / (sid + '.webp') if work else target
        assert hashlib.sha256(src.read_bytes()).hexdigest() == digest, sid
        with Image.open(src) as im:
            assert im.format == 'WEBP' and im.size == (512, 512) and 'A' in im.getbands(), sid
            a = im.getchannel('A')
            assert a.getextrema() == (0, row.get('previewRGBA', [255])[-1]), sid
            x, y, right, bottom = a.getbbox()
            assert min(x, y, 512 - right, 512 - bottom) > 0, sid
            assert [x, y, right-1, bottom-1] == row['alphaBounds'], sid
        assert not row['missingTextures'] and not row['missingParticleTextures'], sid
        if work:
            report = json.loads((work / (sid + '.webp.json')).read_text('utf8'))
            assert report['imageHashMatches'] and not report['missingVisibleTextures'], sid
            assert report['modelSha256'] == row['modelSha256'], sid
            assert report['previewSha256'] == digest, sid
            assert [t['sha256'] for t in report['textureSources']] == [t['sha256'] for t in row['textureSources']], sid
        images[target] = src
        fields = ('previewSha256', 'alphaBounds', 'assetSource', 'rendererNotes')
        updates[sid] = [{k: row[k] for k in fields}, row['teamColorSource']['sourceLines'],
                        row.get('nativeSourceCommit')]

    # The source model, texture hashes, pose and team are identical to the audited base.
    script = """/* D02 static renders. Retain the verified MDX/BLP records and update D02 evidence. */
((db,updates)=>{
  if(db.meta.sha256!=='%s')throw Error('Unexpected map for D02 monster previews');
  const revision='70d02-v63-20261218';
  for(const [id,[changed,lines,native]] of Object.entries(updates)){
    const m=db.monsters.find(row=>row.id===id), p=m.portraitSource;
    const opacity=p.previewRGBA?.[3]<255;
    db.assets[m.portrait]='./atlas-models/70d02/'+id+'-'+changed.previewSha256.slice(0,12)+'.webp';
    m.portraitRevision=m.portraitPreviewRevision=revision;
    m.previewRefreshed=true;
    m.previewReferenceNote=opacity?'依照 D02 的待機姿勢重繪，保留遊戲中的半透明效果。':'依照 D02 的待機姿勢與原始貼圖重繪。';
    Object.assign(p,changed,{mapSha256:db.meta.sha256,kind:'Ro-Online 7.0d02 實際 MDX／BLP 靜態渲染'});
    if(native)p.nativeSourceCommit=native;
    else delete p.nativeSourceCommit;
    p.teamColorSource.sourceLines=lines;
    p.teamColorSource.evidence.forEach((e,i)=>{e.line=lines[i]});
  }
  const count=Object.keys(updates).length;
  Object.assign(db.meta,{modelPreviewRevision:revision,modelPreviewRefreshCount:count,
    modelPreviewReusedCount:db.monsters.length-count});
})(window.RODB,%s);
""" % (plan['sourceMapSha256'], json.dumps(updates, separators=(',', ':')))
    if work:
        for target, src in images.items():
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(src.read_bytes())
        LOADER.write_bytes(script.encode())
    else:
        assert LOADER.read_text('utf8') == script
    print(f'{len(images)} D02 monster images verified, loader {hashlib.sha256(script.encode()).hexdigest()[:12]}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Checks require assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-from', type=Path, help='Render output directory. Omit to check the release.')
    package(parser.parse_args().write_from)
