/* D02 static renders. Retain the verified MDX/BLP records and update D02 evidence. */
((db,updates)=>{
  if(db.meta.sha256!=='e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2')throw Error('Unexpected map for D02 monster previews');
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
})(window.RODB,{"O00C":[{"previewSha256":"deca7a703234a937971a1ea65d57c8180a6beb0641705854a25a7061f788f18a","alphaBounds":[47,38,464,472],"assetSource":"Ro-Online 7.0d02-v63 map","rendererNotes":{"opacity":"Apply unit alpha once to the resolved, resized image."}},[3606,98055],null],"UNMR":[{"previewSha256":"ef797994b418c68b30c55bfc23892eb6a3a5e87197993fc297f968540d9855f7","alphaBounds":[112,38,409,473],"assetSource":"Ro-Online 7.0d02-v63 + verified native dependencies","rendererNotes":{"opacity":"Apply unit alpha once to the resolved, resized image."}},[55286,98055,60385],"842b1f155a4a0869783ac4bfc551b588ff9e8368"],"uswb":[{"previewSha256":"47e0710dd7c9215dcf2e6f1f96ce82e2eafa729f00532ba64228e69f5632af88","alphaBounds":[85,38,426,473],"assetSource":"Ro-Online 7.0d02-v63 map","rendererNotes":{"cutout":"Depth and solid coverage after material alpha test."}},[3551,98055],null],"u00F":[{"previewSha256":"c0c92d0202d5f12cc83871c43d2139ef8ae0132583256e66b9fb8cf8dc9e9da3","alphaBounds":[41,154,471,357],"assetSource":"Ro-Online 7.0d02-v63 map","rendererNotes":{"cutout":"Depth and solid coverage after material alpha test."}},[3598,98055,3599],null],"n02G":[{"previewSha256":"adedc9ae5f9fd336bafbd70b76bf6fb57c3bbe11cf0d1f6da07712fb010da65b","alphaBounds":[41,38,470,471],"assetSource":"Ro-Online 7.0d02-v63 map","rendererNotes":{"cutout":"Depth and solid coverage after material alpha test."}},[4374,98055],null],"n02H":[{"previewSha256":"64bf0a27dc66e78db0ac50f992adf3b29d3c90ebe596bfd139550ff708fe0bc3","alphaBounds":[41,38,470,471],"assetSource":"Ro-Online 7.0d02-v63 map","rendererNotes":{"cutout":"Depth and solid coverage after material alpha test."}},[4093,98055],null]});
