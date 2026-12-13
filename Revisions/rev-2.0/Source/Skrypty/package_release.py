#!/usr/bin/env python3
"""Package the frozen, verified SMD2000 BETA project and direct downloads."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ap=argparse.ArgumentParser()
ap.add_argument('release', type=Path)
ap.add_argument('destination', type=Path)
a=ap.parse_args()
p=a.release.resolve(); dest=a.destination.resolve(); dest.mkdir(parents=True,exist_ok=True)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def ignored(f): return '__pycache__' in f.parts or f.suffix in {'.pyc','.kicad_prl'} or f.name.endswith('~') or f.name.startswith('~')
audit=json.loads((p/'Weryfikacja/FINAL_CAM_ASSEMBLY_AUDIT.json').read_text())
assert not any(audit['drc'].values()) and audit['erc_violations']==0
for label,ext in [('pcb','.kicad_pcb'),('schematic','.kicad_sch')]:
 assert sha(p/('KiCad/PISTORM_X_SMD2000_BETA'+ext))==audit['source_sha256'][label], 'Source changed after export'
for rel in ['00_CZYTAJ_NAJPIERW_PL.txt',
 'BOM/PISTORM_X_SMD2000_BETA_REV2_0_BOM.xlsx',
 'iBOM/PISTORM_X_SMD2000_BETA_REV2_0_iBOM.html',
 'Schemat/PISTORM_X_SMD2000_BETA_REV2_0_SCHEMAT.pdf',
 'Podglad/PISTORM_X_SMD2000_BETA_REV2_0_PODGLAD_3D.png',
 'Dokumentacja/AUDYT_ELEKTRYCZNY_PCB_PL.txt',
 'Weryfikacja/ROUTED_ELECTRICAL_AUDIT.json',
 'Weryfikacja/ACTUAL_COPPER_POWER_GROUND_AUDIT.json',
 'Weryfikacja/GEOMETRY_FINAL.json',
 'Weryfikacja/FOUR_MOUNTS_COPPER_FINAL.json',
 'Weryfikacja/BLANK_EXTENSION_COPPER_FINAL.json',
 'Weryfikacja/CPU_CONTACT_COPPER_AUDIT.json',
 'Weryfikacja/POWER_FEED_GEOMETRY.json',
 'JLCPCB/PCB/PISTORM_X_SMD2000_BETA_REV2_0_GERBER.zip']:
 assert (p/rel).is_file(), rel
for name in ['ROUTED_ELECTRICAL_AUDIT', 'ACTUAL_COPPER_POWER_GROUND_AUDIT',
             'GEOMETRY_FINAL', 'FOUR_MOUNTS_COPPER_FINAL', 'BLANK_EXTENSION_COPPER_FINAL',
             'CPU_CONTACT_COPPER_AUDIT', 'POWER_FEED_GEOMETRY']:
 record=json.loads((p/'Weryfikacja'/(name+'.json')).read_text())
 assert record.get('pcb_sha256')==audit['source_sha256']['pcb'], 'Stale report: '+name
preview=json.loads((p/'Podglad/3D/PREVIEW_MANIFEST.json').read_text())
assert preview['source_pcb_sha256']==audit['source_sha256']['pcb'] and preview['production_unchanged']
# A complete reproducible list includes source files, CAM, reports and previews.
manifest=p/'Weryfikacja/RELEASE_MANIFEST_SHA256.json'
rows=[{'path':f.relative_to(p).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)}
      for f in sorted(p.rglob('*')) if f.is_file() and not ignored(f) and f!=manifest]
manifest.write_text(json.dumps({'release':'PISTORM X SMD2000 BETA REV. 2.0',
 'date':'2026-12-01','status':'CAD checked; prototype pending hardware and firmware tests',
 'source_sha256':audit['source_sha256'],'files':rows},ensure_ascii=False,indent=2)+'\n')

def archive(src, out, prefix):
 files=[f for f in sorted(src.rglob('*')) if f.is_file() and not ignored(f)]
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for f in files:z.write(f,Path(prefix)/f.relative_to(src))
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  assert len(z.infolist())==len(files)
 return {'path':str(out),'bytes':out.stat().st_size,'sha256':sha(out),'files':len(files),'zip_crc':'PASS'}

results=[]
results.append(archive(p,dest/'PISTORM_X_SMD2000_BETA_REV2_0_MASTER.zip',p.name))
results.append(archive(p/'JLCPCB',dest/'PISTORM_X_SMD2000_BETA_REV2_0_JLCPCB.zip','JLCPCB'))
for rel in [
 'JLCPCB/PCB/PISTORM_X_SMD2000_BETA_REV2_0_GERBER.zip',
 'BOM/PISTORM_X_SMD2000_BETA_REV2_0_BOM.xlsx',
 'iBOM/PISTORM_X_SMD2000_BETA_REV2_0_iBOM.html',
 'Schemat/PISTORM_X_SMD2000_BETA_REV2_0_SCHEMAT.pdf',
 'Podglad/PISTORM_X_SMD2000_BETA_REV2_0_PODGLAD_3D.png',
 '00_CZYTAJ_NAJPIERW_PL.txt']:
 f=p/rel
 name='PISTORM_X_SMD2000_BETA_REV2_0_CZYTAJ_NAJPIERW.txt' if f.name=='00_CZYTAJ_NAJPIERW_PL.txt' else f.name
 out=dest/name
 if f.resolve()!=out.resolve():shutil.copy2(f,out)
 results.append({'path':str(out),'bytes':out.stat().st_size,'sha256':sha(out)})
report=dest/'PACKAGE_VERIFICATION.json'
report.write_text(json.dumps({'source_sha256':audit['source_sha256'],'deliverables':results},indent=2)+'\n')
print(json.dumps({'deliverables':results,'report':str(report)},indent=2))
