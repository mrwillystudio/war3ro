/* D02 job portraits, keyed by unit ID. The wolf rider is a form of H00Q. */
((db,paths)=>{
  if(db.meta.sha256!=='e742a531028e4a84e39a4670d03c5ee364ac0a1156638880f34a8b633acc21f2')throw Error('Unexpected map for class gallery');
  for(const job of db.jobs){
    if(!paths[job.id])throw Error('No class portrait for '+job.id);
    job.model=paths[job.id];
    if(job.id==='H00Q')job.riderModel=paths.H0R1;
  }
})(window.RODB,{
  "H001": "./atlas-models/jobs/H001-e9dea67e47a1.webp",
  "H004": "./atlas-models/jobs/H004-92281c15c03c.webp",
  "H005": "./atlas-models/jobs/H005-bc241ce53711.webp",
  "H000": "./atlas-models/jobs/H000-750aa640e73a.webp",
  "H007": "./atlas-models/jobs/H007-c418b238c365.webp",
  "H008": "./atlas-models/jobs/H008-e993ce46dac7.webp",
  "E000": "./atlas-models/jobs/E000-70847fe3de76.webp",
  "H00B": "./atlas-models/jobs/H00B-6696c0539925.webp",
  "H02F": "./atlas-models/jobs/H02F-ace6d5f1a41a.webp",
  "HRK1": "./atlas-models/jobs/HRK1-5cff4319e3d6.webp",
  "H00I": "./atlas-models/jobs/H00I-8e77ab8a9c81.webp",
  "H02O": "./atlas-models/jobs/H02O-fee07d64ec4d.webp",
  "H00E": "./atlas-models/jobs/H00E-ff0a1ba2b165.webp",
  "H02E": "./atlas-models/jobs/H02E-15ecba6885a3.webp",
  "E002": "./atlas-models/jobs/E002-79a2ef455288.webp",
  "H00K": "./atlas-models/jobs/H00K-af005e351e25.webp",
  "H00Q": "./atlas-models/jobs/H00Q-d17d508ebc5f.webp",
  "E004": "./atlas-models/jobs/E004-52568714f43c.webp",
  "E00G": "./atlas-models/jobs/E00G-f7c97bc1c045.webp",
  "E0GY": "./atlas-models/jobs/E0GY-85538cfb3d40.webp",
  "H00F": "./atlas-models/jobs/H00F-d53ac37450f2.webp",
  "Otch": "./atlas-models/jobs/Otch-3447a315276d.webp",
  "H00G": "./atlas-models/jobs/H00G-cacbf0f15257.webp",
  "N00F": "./atlas-models/jobs/N00F-c24d4ffbafc4.webp",
  "H00H": "./atlas-models/jobs/H00H-3f2ac5a985a6.webp",
  "O001": "./atlas-models/jobs/O001-98a723fe4233.webp",
  "Obla": "./atlas-models/jobs/Obla-1233def17f65.webp",
  "E003": "./atlas-models/jobs/E003-eac2e8d988d2.webp",
  "H00W": "./atlas-models/jobs/H00W-cba1cfe9a841.webp",
  "H011": "./atlas-models/jobs/H011-81a6f1d023d1.webp",
  "O00K": "./atlas-models/jobs/O00K-21ee52b83230.webp",
  "H020": "./atlas-models/jobs/H020-47cb19aab7aa.webp",
  "Ofar": "./atlas-models/jobs/Ofar-23e344c5177a.webp",
  "Oshd": "./atlas-models/jobs/Oshd-c800ea6d67ed.webp",
  "E006": "./atlas-models/jobs/E006-f4d95df050e3.webp",
  "O008": "./atlas-models/jobs/O008-f7cc3061c3e5.webp",
  "OK01": "./atlas-models/jobs/OK01-36d22772ddc5.webp",
  "H0R1": "./atlas-models/jobs/H0R1-1fcbb37ff53e.webp"
});
