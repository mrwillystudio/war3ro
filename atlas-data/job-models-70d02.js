/* D02 job portraits, keyed by unit ID. The wolf rider is a form of H00Q. */
((db,paths)=>{
  if(db.meta.sha256!=='e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2')throw Error('Unexpected map for class gallery');
  for(const job of db.jobs){
    if(!paths[job.id])throw Error('No class portrait for '+job.id);
    job.model=paths[job.id];
    if(job.id==='H00Q')job.riderModel=paths.H0R1;
  }
})(window.RODB,{
  "H001": "./atlas-models/jobs/H001-e596484fb9dd.webp",
  "H004": "./atlas-models/jobs/H004-41b92095071f.webp",
  "H005": "./atlas-models/jobs/H005-8294272b67e8.webp",
  "H000": "./atlas-models/jobs/H000-a5c537600ea2.webp",
  "H007": "./atlas-models/jobs/H007-2f917eca46c7.webp",
  "H008": "./atlas-models/jobs/H008-b9a76d9bb751.webp",
  "E000": "./atlas-models/jobs/E000-70847fe3de76.webp",
  "H00B": "./atlas-models/jobs/H00B-6696c0539925.webp",
  "H02F": "./atlas-models/jobs/H02F-ace6d5f1a41a.webp",
  "HRK1": "./atlas-models/jobs/HRK1-bef08fde7ccd.webp",
  "H00I": "./atlas-models/jobs/H00I-ab85a1aca538.webp",
  "H02O": "./atlas-models/jobs/H02O-1f07e575c79c.webp",
  "H00E": "./atlas-models/jobs/H00E-d44602e5c862.webp",
  "H02E": "./atlas-models/jobs/H02E-15ecba6885a3.webp",
  "E002": "./atlas-models/jobs/E002-79a2ef455288.webp",
  "H00K": "./atlas-models/jobs/H00K-73a13cb56d47.webp",
  "H00Q": "./atlas-models/jobs/H00Q-5a0ed292d7cb.webp",
  "E004": "./atlas-models/jobs/E004-f143b2d4c94c.webp",
  "E00G": "./atlas-models/jobs/E00G-e1517c0d7e60.webp",
  "E0GY": "./atlas-models/jobs/E0GY-85538cfb3d40.webp",
  "H00F": "./atlas-models/jobs/H00F-f8e494c3f437.webp",
  "Otch": "./atlas-models/jobs/Otch-3447a315276d.webp",
  "H00G": "./atlas-models/jobs/H00G-9cb42251809b.webp",
  "N00F": "./atlas-models/jobs/N00F-db3e135e0db5.webp",
  "H00H": "./atlas-models/jobs/H00H-abb8d2da62af.webp",
  "O001": "./atlas-models/jobs/O001-5a0be318105e.webp",
  "Obla": "./atlas-models/jobs/Obla-9571e90ea8fc.webp",
  "E003": "./atlas-models/jobs/E003-eac2e8d988d2.webp",
  "H00W": "./atlas-models/jobs/H00W-a8125ce36e57.webp",
  "H011": "./atlas-models/jobs/H011-8f30086b1326.webp",
  "O00K": "./atlas-models/jobs/O00K-26d72b1d9595.webp",
  "H020": "./atlas-models/jobs/H020-b7973ce4ea77.webp",
  "Ofar": "./atlas-models/jobs/Ofar-23e344c5177a.webp",
  "Oshd": "./atlas-models/jobs/Oshd-c800ea6d67ed.webp",
  "E006": "./atlas-models/jobs/E006-87da8da00453.webp",
  "O008": "./atlas-models/jobs/O008-c221aaf6a710.webp",
  "OK01": "./atlas-models/jobs/OK01-a1b64ec49a25.webp",
  "H0R1": "./atlas-models/jobs/H0R1-1fcbb37ff53e.webp"
});
