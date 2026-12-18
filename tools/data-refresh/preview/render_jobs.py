"""Build the D02 class gallery from the owner's map and local Warcraft archives.
Call from the repository root after building the shared static rasterizer.
Source assets, animation samples and detailed debug reports stay in the work directory.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

from rebuild_previews import ROOT, Archive, canonical, merge_attachment, render
from parse_objects import parse, parse_wts

MAP_HASH = 'e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2'
EQUIPMENT = {'A0EI','A0BL','A0F8','AWI0','AWF0','A0HW','A0CF','A0GK','A0BK','A0H2','AFX0'}
# Facing is measured from the positive X axis in the posed MDX coordinate system.
# Values are front baseline, left offset and optional sample time in milliseconds.
CAMERAS = {
    'H004': (0,15,167), 'H000': (0,10,167), 'E000': (0,14,167),
    'H00B': (0,10,770), 'H02F': (0,14,0), 'HRK1': (0,15,800),
    'H00I': (0,10,1000), 'H02O': (0,15,2650),
    'H00E': (0,13,1021), 'H02E': (0,15,750), 'E002': (0,11,0),
    'H00K': (0,13,0), 'H00Q': (0,13,0), 'H0R1': (0,15,0),
    'E00G': (0,15,5400), 'E0GY': (0,11,0), 'H00F': (0,10,100),
    'H00G': (0,13,33133), 'N00F': (0,15,333), 'H00H': (0,14,333),
    'O001': (0,11,167), 'Obla': (0,14,633), 'E003': (0,10,0),
    'H00W': (0,15,3333), 'H011': (0,15,3333),
    'Ofar': (0,13,33), 'Oshd': (0,13,33), 'OK01': (-14,12,650),
}
# Lift the camera for riders, particularly the Royal Guard behind its griffin.
PITCHES = {'H02O':36, 'H0R1':19, 'HRK1':20, 'OK01':13}
TEAM = 0

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

class Gallery:
    def __init__(self, work, game, native):
        if digest(game.read_bytes()) != MAP_HASH:
            raise ValueError('Expected the reviewed D02 source map')
        self.output = work.resolve()
        self.output.mkdir(parents=True,exist_ok=True)
        self.assets = self.output/'source-assets'
        self.sources = {}
        self.archives = [(game.name,Archive(game))]
        self.native = native
        self.mpqs = iter(['War3Patch.mpq','War3x.mpq','war3.mpq'])
        for ext in ('wts','w3u','w3a'):
            name='war3map.'+ext
            (self.output/name).write_bytes(self.archives[0][1].read_file(name))
        wts=parse_wts(self.output/'war3map.wts')
        def objects(name):
            return {o['id']:o['fields'] for o in parse(self.output/name,wts)['objects']}
        self.units=objects('war3map.w3u')
        self.abilities=objects('war3map.w3a')

    def get(self,path,model=False):
        key=canonical(path,model)
        if not key or ':' in key or '..' in key.split('/'):
            return None
        target=self.assets/key
        if key in self.sources:
            return target
        for name,archive in self.archives:
            data=archive.read_file(key.replace('/','\\'))
            if data:
                break
        else:
            for name in self.mpqs:
                archive=Archive(self.native/name)
                self.archives.append((name,archive))
                data=archive.read_file(key.replace('/','\\'))
                if data:
                    break
            else:
                return None
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(data)
        self.sources[key]=dict(archive='D02' if archive is self.archives[0][1] else name,sha256=digest(data))
        return target

    def pose(self,path,output,yaw,pitch,frame=None):
        model=self.get(path,True)
        if not model:
            raise FileNotFoundError(path)
        cmd=['node',str(ROOT/'sample_render.cjs'),str(model),str(output)]
        if frame is None and (yaw,pitch)!=(12,16):
            subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
            frame=read(output)['frame']
        if frame is not None:
            cmd.extend([str(frame),str(yaw),str(pitch)])
        subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
        return read(output)

    def generate(self,id):
        unit=self.units[id]
        front,offset,frame=CAMERAS.get(id,(0,12,None))
        assert 10<=offset<=15
        yaw=front+offset
        pitch=PITCHES.get(id,16)
        scene_path=self.output/(id+'.scene.json')
        scene=self.pose(unit['umdl'],scene_path,yaw,pitch,frame)
        assert scene['interval'][0]<=scene['frame']<=scene['interval'][1]
        attachments=[]
        def add(spec,child):
            merge_attachment(scene,child,spec)
            attachments.append(dict(**spec,modelSha256=child['modelSha256'],frame=child['frame'],
                sequence=child['sequence'],geosets=len(child['geosets']),particles=child['limits']['particlesOmitted']))
        skills=unit.get('uabi','').split(',')
        for a in skills:
            if a not in EQUIPMENT:continue
            fields=self.abilities[a]
            spec=dict(path=fields['atat:0:0'],point=fields['ata0:0:0'],ability=a)
            child=self.pose(spec['path'],self.output/(id+'-'+a+'.json'),yaw,pitch)
            add(spec,child)
        for n in scene['attachments']:
            if n.get('path') and n['visibility']>.001 and n['path'].lower().endswith(('.mdl','.mdx')):
                child=self.pose(n['path'],self.output/(id+'-node'+str(n['id'])+'.json'),yaw,pitch)
                add(dict(path=n['path'],point=n['name'],node=n['id']),child)
        for texture in scene['textures']:
            if texture['replaceableId'] in (1,2):
                kind='TeamColor' if texture['replaceableId']==1 else 'TeamGlow'
                texture['path']=f'ReplaceableTextures\\{kind}\\{kind}{TEAM:02}.blp'
            self.get(texture['path'])
        scene_path.write_text(json.dumps(scene,separators=(',',':')),'utf8')
        image=self.output/(id+'.webp')
        color=[unit.get('ucl'+c,255) for c in 'rgb']
        result=render(scene_path,self.assets,image,yaw=yaw,pitch=pitch,size=512,unit_color=color)
        dependencies={}
        for path in [canonical(unit['umdl'],True),*(canonical(a['path'],True) for a in attachments),
                     *(canonical(t['path']) for t in result['textureSources'] if t['found'])]:
            dependencies[path]=self.sources[path]
        row=dict(id=id,model=unit['umdl'],modelSha256=scene['modelSha256'],teamColor=TEAM,
            modelColor=color,sequence=result['sequence'],frame=result['frame'],interval=scene['interval'],
            frontBaseline=front,leftOffset=offset,camera=result['camera'],attachments=attachments,
            footGlowAbility='A0GI' if 'A0GI' in skills else None,hiddenGeosets=result['hiddenGeosets'],
            missingVisibleTextures=result['missingVisibleTextures'],limits=result['limits'],
            unavailableTextureSlots=[t['path'] for t in result['textureSources'] if not t['found']],
            sources=dependencies,alphaBounds=result['alphaBounds'],previewSha256=result['previewSha256'])
        (self.output/(id+'.record.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),'utf8')
        return row

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--map',type=Path,required=True)
    parser.add_argument('--native',type=Path,required=True)
    parser.add_argument('--only',nargs='+')
    args=parser.parse_args()
    gallery=Gallery(args.work,args.map,args.native)
    ids=[j['id'] for j in read(ROOT.parent/'job-paths-70d02.json')]
    assert gallery.abilities['ARD1']['Emeu:1:0']=='H0R1'
    ids.append('H0R1')  # Rider appearance belongs to H00Q, not another profession.
    failed=[]
    for id in args.only or ids:
        assert id in ids
        try:
            row=gallery.generate(id)
            print(id,row['sequence'],row['frame'],row['alphaBounds'],row['unavailableTextureSlots'],flush=True)
        except Exception as exc:
            print(id,repr(exc),flush=True)
            failed.append(id)
    if failed:
        sys.exit('Check failed classes: '+', '.join(failed))
