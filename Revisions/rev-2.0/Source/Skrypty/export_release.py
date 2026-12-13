#!/usr/bin/python3
"""Export fabrication and assembly data from one frozen KiCad board.

Run with system Python containing pcbnew. Does not modify the source board.
"""
from __future__ import annotations
import argparse, collections, csv, hashlib, json, os, pathlib, re, shutil, subprocess, sys, zipfile
import pcbnew as k

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write_json(p, obj):
    p=pathlib.Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def nat(s): return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)',s)]
def csv_write(path, fields, rows, sep=','):
    with pathlib.Path(path).open('w',encoding='utf-8-sig' if sep==';' else 'utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter=sep,quoting=csv.QUOTE_ALL);w.writeheader();w.writerows(rows)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('release');ap.add_argument('--tool-root',required=True);args=ap.parse_args()
    p=pathlib.Path(args.release).resolve(); tool=pathlib.Path(args.tool_root).resolve()
    pcb=p/'KiCad/PISTORM_X_SMD2000_BETA.kicad_pcb'; sch=pcb.with_suffix('.kicad_sch')
    before={'pcb':sha(pcb),'schematic':sha(sch)}
    if '(copper_finish "ENIG")' not in pcb.read_text():
        raise RuntimeError('Native surface finish does not match the ENIG fabrication instructions')
    for d in ['Gerber/gerbers','Gerber/drills','Weryfikacja','BOM','iBOM','JLCPCB/PCB','JLCPCB/PCBA','JLCPCB/SZABLON']:(p/d).mkdir(parents=True,exist_ok=True)
    def run(cmd,log,env=None):
        r=subprocess.run([str(x) for x in cmd],cwd=p/'KiCad',capture_output=True,text=True,env=env)
        (p/'Weryfikacja'/log).write_text(r.stdout+'\n'+r.stderr)
        if r.returncode:raise RuntimeError(f'{log}: command exited {r.returncode}')
    layers='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts'
    run(['kicad-cli','pcb','drc','--schematic-parity','--format','json','--output',p/'Weryfikacja/FINAL_DRC.json',pcb],'FINAL_DRC.log')
    drc=json.loads((p/'Weryfikacja/FINAL_DRC.json').read_text())
    dsum={key:len(drc.get(key,[])) for key in ['violations','unconnected_items','schematic_parity']}
    if any(dsum.values()):raise RuntimeError(f'Final DRC/parity not clean: {dsum}')
    run(['kicad-cli','sch','erc','--format','json','--output',p/'Weryfikacja/FINAL_ERC.json',sch],'FINAL_ERC.log')
    erc=json.loads((p/'Weryfikacja/FINAL_ERC.json').read_text())
    ev=[v for s in erc.get('sheets',[]) for v in s.get('violations',[])]
    if ev:raise RuntimeError(f'Final ERC not clean: {len(ev)}')
    run(['kicad-cli','sch','export','netlist','--format','kicadxml','--output',p/'Weryfikacja/FINAL_NETLIST.xml',sch],'NETLIST_EXPORT.log')
    run(['kicad-cli','pcb','export','gerbers','--no-protel-ext','--layers',layers,'--output',p/'Gerber/gerbers',pcb],'GERBER_EXPORT.log')
    run(['kicad-cli','pcb','export','drill','--format','excellon','--drill-origin','absolute','--excellon-units','mm','--excellon-zeros-format','decimal','--excellon-separate-th','--generate-map','--map-format','svg','--output',p/'Gerber/drills',pcb],'DRILL_EXPORT.log')
    run(['kicad-cli','pcb','export','pos','--side','both','--format','csv','--units','mm','--output',p/'Weryfikacja/NATIVE_ALL_POSITIONS.csv',pcb],'POSITIONS_EXPORT.log')
    b=k.LoadBoard(str(pcb)); fps={f.GetReference():f for f in b.GetFootprints()}
    if b.GetCopperLayerCount()!=4 or abs(b.GetDesignSettings().GetBoardThickness()/1e6-1.6)>1e-6:
        raise RuntimeError('Native layer count or thickness differs from release instructions')
    gerbers=[]
    for f in sorted((p/'Gerber/gerbers').glob('*.gbr')):
        t=f.read_text(); attrs=re.findall(r'%TF\.FileFunction,([^*]+)\*%',t)
        gerbers.append({'name':f.name,'file_function':attrs,'sha256':sha(f),'bytes':f.stat().st_size})
    if len(gerbers)!=11:raise RuntimeError(f'Expected11 Gerbers, got{len(gerbers)}')
    copper=[g for g in gerbers if any(a.startswith('Copper,') for a in g['file_function'])]
    if len(copper)!=4:raise RuntimeError('Expected4 copper layers')
    expected=[]
    def record(plated,d,x,y):return (bool(plated),round(d,6),float(x),float(y))
    for t in b.GetTracks():
        if isinstance(t,k.PCB_VIA):
            q=t.GetPosition(); expected.append(record(True,t.GetDrillValue()/1e6,q.x/1e6,-q.y/1e6))
    for f in fps.values():
        for pad in f.Pads():
            d=pad.GetDrillSize()
            if not d.x and not d.y:continue
            if d.x!=d.y:raise RuntimeError('Oval hole requires explicit audit support')
            q=pad.GetPosition();expected.append(record(pad.GetAttribute()!=k.PAD_ATTRIB_NPTH,d.x/1e6,q.x/1e6,-q.y/1e6))
    actual=[];drills=[]
    for f in sorted((p/'Gerber/drills').glob('*.drl')):
        plated='-NPTH' not in f.name;tools={};active=None;count=0
        for line in f.read_text().splitlines():
            m=re.fullmatch(r'T(\d+)C([0-9.]+)',line)
            if m:tools[int(m[1])]=float(m[2]);continue
            m=re.fullmatch(r'T(\d+)',line)
            if m:active=int(m[1]);continue
            m=re.fullmatch(r'X(-?[0-9.]+)Y(-?[0-9.]+)',line)
            if m:
                actual.append(record(plated,tools[active],float(m[1]),float(m[2])));count+=1
        drills.append({'name':f.name,'plated':plated,'holes':count,'tools_mm':tools,'sha256':sha(f)})
    # Decimal Excellon is quantized to 0.001 mm. Compare original native positions
    # one-to-one within half a grid step, rather than relying on Python versus
    # printf tie-breaking at exactly x.xxx5. Hole spacing is orders of magnitude
    # larger, so the closest compatible hit is unambiguous.
    remaining=list(actual);missing=[];drill_axis_error=0.0
    for wanted in expected:
        candidates=[(max(abs(wanted[2]-q[2]),abs(wanted[3]-q[3])),i)
                    for i,q in enumerate(remaining) if wanted[:2]==q[:2]]
        if not candidates or min(candidates)[0]>.000501:
            missing.append(wanted);continue
        error,i=min(candidates);drill_axis_error=max(drill_axis_error,error);remaining.pop(i)
    if missing or remaining:raise RuntimeError(f'Native drill mismatch: missing{missing[:4]},extra{remaining[:4]}')
    # Native position export preserves KiCad's bottom-side rotation convention.
    native={r['Ref']:r for r in csv.DictReader((p/'Weryfikacja/NATIVE_ALL_POSITIONS.csv').open())}
    smt=sorted([r for r in fps if re.fullmatch(r'[CRU]\d+',r)],key=nat)
    if smt!=['C1','C2','C3','C4','C5','C6','C7','C8','C9','C10','R1','R2','U1','U2','U4']:raise RuntimeError(f'Unexpected SMT population{ smt }')
    spec={
      'C1':('10uF 16V X7R 10% 0805','10uF 16V X7R 10% 0805','Wejście AMS1117: +5V do GND.','Specyfikacja projektu'),
      'C2':('22uF 10V MnO2 tantalum Case A','T491A226K010AT','Pad1 (+) do +3.3V; pad2 do GND.','https://www.advanced-monolithic.com/pdf/ds1117.pdf'),
      'U1':('CPLD XC95144XL TQFP100','XC95144XL-10TQG100C','Wymaga wsadu BETA zgodnego z nową płytką.','https://docs.amd.com/v/u/en-US/ds056'),
      'U2':('AMS1117-3.3 SOT-223','AMS1117-3.3','1=GND;2/tab=+3.3V;3=+5V. Własny zapas.','https://www.advanced-monolithic.com/pdf/ds1117.pdf'),
      'U4':('CY62177ESL-55ZXI TSOP-I-48','CY62177ESL-55ZXI','32 Mbit, tryb 16-bit, +5 V. Widoczny RAM zależy od wsadu.','https://www.infineon.com/assets/row/public/documents/non-assigned/49/infineon-cy62177esl-55zxi-datasheet-en.pdf')}
    for ref in [f'C{i}' for i in range(3,11)]:spec[ref]=('100nF 50V X7R 10% 0805','C0805C104K5RACTU','Odsprzęganie '+('+5V SRAM.' if ref=='C10' else '+3.3V CPLD.'),'Źródłowy X500 BETA REV1.1/1.2')
    for ref in ['R1','R2']:spec[ref]=('10kOhm 1% >=0.125W 0805','10kOhm 1% >=0.125W 0805','E do +5V.' if ref=='R1' else 'BG_CORE do GND.','Źródłowy X500 BETA REV1.1/1.2')
    bom=[];cpl=[];full=[];orientation=[]
    for ref in smt:
        f=fps[ref];desc,mpn,note,source=spec[ref];n=native[ref];side='Top' if f.GetLayer()==k.F_Cu else 'Bottom'
        bom.append({'Comment':mpn,'Designator':ref,'Footprint':str(f.GetFPID().GetUniStringLibId()),'LCSC Part #':'','Quantity':1})
        cpl.append({'Designator':ref,'Mid X':n['PosX'],'Mid Y':n['PosY'],'Layer':side,'Rotation':n['Rot']})
        full.append({'ref':ref,'value':f.GetValue(),'part':mpn,'package':str(f.GetFPID().GetLibItemName()).split('_',1)[-1],'quantity':1,'side':side,'assembly':'SMT','note':note,'source':source})
        pads=[]
        for pad in f.Pads():
            if pad.GetNumber() in ['1','2','3','37','47']:
                q=pad.GetPosition();pads.append({'pin':pad.GetNumber(),'net':pad.GetNetname(),'x':q.x/1e6,'y':q.y/1e6})
        orientation.append({'ref':ref,'pcb_angle_deg':f.GetOrientationDegrees(),'native_CPL_angle_deg':float(n['Rot']),'side':side,'key_pads':pads})
    manual=[]
    for ref in sorted(set(fps)-set(smt),key=nat):
        f=fps[ref];qty=0;note='';mount='PCB feature'
        if ref=='J1':note='Złącze krawędziowe CPU86 wykonane jako część PCB.'
        elif ref=='J2':qty=1;mount='THT';note='Gniazdo żeńskie 2×20, 2.54 mm od F.Cu; wysokość do czterech dystansów Pi 4B.'
        elif ref=='J3':mount='THT optional';note='Opcjonalna listwa 1×6 JTAG od B.Cu; 1=3.3V, 2=GND, 3=TDI, 4=TMS, 5=TCK, 6=TDO.'
        elif ref=='J5':mount='THT optional';note='Opcjonalna listwa 1×2 od B.Cu; 1=GND, 2=+5V, ta sama szyna co slot, bez separacji źródeł.'
        elif ref.startswith('H'):note='Otwór NPTH 2.8 mm, dystans M2.5 dobrany do gniazda GPIO.'
        elif ref in ['JP6','JP8']:note='ZALUTOWAĆ dla zgodności z obwodem X500 BETA.'
        elif ref=='JP7':note='OTWARTA; BGACK do OPT_PIN. Nie zamykać razem z JP10.'
        elif ref=='JP10':note='OTWARTA; OVR do OPT_PIN. Nie zamykać razem z JP7.'
        elif ref=='JP9':note='OTWARTA; BOSS (slot 20) do GND; konfiguracja zależna od płyty i wsadu.'
        elif ref in ['JP2','JP3','JP4','JP5']:note='OTWARTA; tylko wyprowadzenie sygnału do TP, bez wolnego wejścia CPLD.'
        elif ref.startswith('TP'):note='Punkt AUX za odpowiednią zworką FC0/FC1/FC2/BERR; bez połączenia do CPLD.'
        manual.append({'Designator':ref,'Value':f.GetValue(),'Footprint':str(f.GetFPID().GetUniStringLibId()),'Assembly':mount,'Quantity':qty,'Note':note})
        full.append({'ref':ref,'value':f.GetValue(),'part':f.GetValue(),'package':str(f.GetFPID().GetLibItemName()).split('_',1)[-1],'quantity':qty,'side':'Top' if f.GetLayer()==k.F_Cu else 'Bottom','assembly':mount,'note':note,'source':'PISTORM_X_SMD2000_BETA.kicad_pcb / schemat REV2.0'})
    csv_write(p/'JLCPCB/PCBA/BOM_JLCPCB_SMT.csv',['Comment','Designator','Footprint','LCSC Part #','Quantity'],bom)
    csv_write(p/'JLCPCB/PCBA/CPL_JLCPCB_SMT.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],cpl)
    csv_write(p/'JLCPCB/PCBA/MONTAZ_RECZNY_I_ZWORKI.csv',list(manual[0]),manual)
    csv_write(p/'BOM/PISTORM_X_SMD2000_BETA_REV2_0_BOM_1PCB.csv',list(full[0]),full,sep=';')
    write_json(p/'BOM/BOM_DATA.json',{'pcb_sha256':before['pcb'],'rows':full})
    write_json(p/'Weryfikacja/ASSEMBLY_ORIENTATION.json',orientation)
    # Include physical PCB features in iBOM so jumper setup remains inspectable.
    import xml.etree.ElementTree as ET
    x=ET.parse(p/'Weryfikacja/FINAL_NETLIST.xml');comps=x.getroot().find('components')
    by_ref={r['ref']:r for r in full}
    for c in comps:
        ref=c.attrib['ref'];fields=c.find('fields')
        if fields is None:fields=ET.SubElement(c,'fields')
        for name,val in [('Montaż',by_ref[ref]['assembly']),('Uwagi',by_ref[ref]['note'])]:ET.SubElement(fields,'field',name=name).text=val
    x.write(p/'iBOM/iBOM_EXTRA.xml',encoding='utf-8',xml_declaration=True)
    env=dict(os.environ);env['INTERACTIVE_HTML_BOM_NO_DISPLAY']='1'
    run(['/usr/bin/python3',tool/'InteractiveHtmlBom/InteractiveHtmlBom/generate_interactive_bom.py','--no-browser','--no-compression','--no-blacklist-virtual','--include-tracks','--include-nets','--highlight-pin1','all','--extra-data-file',p/'iBOM/iBOM_EXTRA.xml','--extra-fields','Montaż,Uwagi','--dest-dir',p/'iBOM','--name-format','PISTORM_X_SMD2000_BETA_REV2_0_iBOM',pcb],'IBOM_EXPORT.log',env)
    shutil.copy2(tool/'InteractiveHtmlBom/LICENSE',p/'iBOM/LICENSE_InteractiveHtmlBom.txt')
    # Gerber upload archive contains fabrication layers and drills only.
    gfiles=sorted((p/'Gerber/gerbers').glob('*.gbr'))+sorted((p/'Gerber/gerbers').glob('*.gbrjob'))+sorted((p/'Gerber/drills').glob('*.drl'))
    outzip=p/'JLCPCB/PCB/PISTORM_X_SMD2000_BETA_REV2_0_GERBER.zip'
    with zipfile.ZipFile(outzip,'w',zipfile.ZIP_DEFLATED) as z:
        for f in gfiles:z.write(f,f.name)
    with zipfile.ZipFile(p/'JLCPCB/SZABLON/PISTORM_X_SMD2000_BETA_REV2_0_PASTE.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in gfiles:
            if any(s in f.name for s in ['F_Paste','B_Paste','Edge_Cuts']):z.write(f,f.name)
    after={'pcb':sha(pcb),'schematic':sha(sch)}
    if before!=after:raise RuntimeError('Source changed during export; repeat from frozen files')
    report={'source_sha256':before,'drc':dsum,'erc_violations':len(ev),'gerbers':gerbers,'drills':drills,'native_holes':len(expected),'CAM_holes':len(actual),'drills_match_native_within_export_precision':True,'drill_coordinate_grid_mm':.001,'drill_coordinate_tolerance_mm':.000501,'maximum_drill_axis_error_mm':drill_axis_error,'copper_layers':4,'thickness_mm':b.GetDesignSettings().GetBoardThickness()/1e6,'SMT_refs':smt,'SMT_top':sum(r['Layer']=='Top' for r in cpl),'SMT_bottom':sum(r['Layer']=='Bottom' for r in cpl),'board_source_unchanged':True,'LCSC_selection':'Blank intentionally; exact parts and assembly rotations require manufacturer catalog review. No order submitted.'}
    write_json(p/'Weryfikacja/FINAL_CAM_ASSEMBLY_AUDIT.json',report)
    print(json.dumps({key:report[key] for key in ['source_sha256','drc','erc_violations','native_holes','CAM_holes','SMT_top','SMT_bottom','board_source_unchanged']},indent=2))

if __name__=='__main__':
    main();sys.stdout.flush();sys.stderr.flush();os._exit(0)
