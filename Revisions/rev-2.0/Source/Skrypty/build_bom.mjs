import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root=process.argv[2];
if(!root) throw new Error('Pass the release directory');
const input=JSON.parse(await fs.readFile(path.join(root,'BOM/BOM_DATA.json'),'utf8'));
const outputDir=process.argv[3] || path.join(root,'BOM');
await fs.mkdir(outputDir,{recursive:true});
const wb=Workbook.create();
const parts=wb.worksheets.add('Części');
const jump=wb.worksheets.add('Zworki');
const font={name:'Arial',size:10,color:'#263447'};
const hdr={fill:'#263447',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},horizontalAlignment:'center',verticalAlignment:'center'};

for(const s of [parts,jump]){
  s.showGridLines=false;s.tabColor=s===parts?'#263447':'#60758A';
  s.getRange('A1:I38').format.font=font;
  s.getRange('A1:I38').format.verticalAlignment='center';
  s.getRange('A1:I38').format.rowHeight=22;
  s.getRange('A1:A38').format.columnWidth=13;
  s.getRange('G1:G38').format.columnWidth=3;
  s.getRange('A2').values=[['PISTORM X SMD2000 — REV. 2.0']];
  s.getRange('A2').format.font={...font,size:15,bold:true};
  s.getRange('A3:F3').format.borders={bottom:{style:'thin',color:'#AAB7C4'}};
}
parts.getRange('A4').values=[['Obsada jednej płytki. Rdzeń X500 BETA REV.1.1; AMS1117-3.3 i SRAM.']];
parts.getRange('A4').format.font={...font,italic:true};
parts.getRange('A6:F6').values=[['Oznaczenie','Element / specyfikacja','Obudowa','szt./PCB','Strona','Montaż']];
parts.getRange('A6:F6').format=hdr;
parts.getRange('H6').values=[['Uwagi montażowe']];parts.getRange('H6').format.font={...font,bold:true};
const physical=input.rows.filter(r=>r.assembly==='SMT'||['J2','J3','J5'].includes(r.ref));
const rows=physical.map(r=>[
  r.ref,r.part,r.ref.startsWith('C')&&r.ref!=='C2'?'0805 / 2012 metric':r.ref.startsWith('R')?'0805 / 2012 metric':r.ref==='C2'?'Case A / EIA 3216-18':r.ref==='U1'?'TQFP-100 / 14×14 mm':r.ref==='U2'?'SOT-223':r.ref==='U4'?'TSOP-I-48 / 18.4×12 mm':r.ref==='J2'?'2×20 / 2.54 mm':r.ref==='J3'?'1×6 / 2.54 mm':'1×2 / 2.54 mm',
  r.quantity,r.side==='Top'?'F.Cu':'B.Cu',r.assembly==='SMT'?'SMT':r.ref==='J2'?'THT':'Opcjonalnie'
]);
rows.push(['H1–H4','Dystanse M2.5 i pasujące śruby','Wysokość do GPIO',4,'Pi 4B','Mechanika']);
const notes=physical.map(r=>[r.note.replaceAll('tryb16','tryb 16').replaceAll('Pin','Pin ')]);
notes.push(['Cztery równe podpory. Otwory PCB Ø2.8 mm; rozstaw 58×49 mm.']);
parts.getRange(`A7:F${6+rows.length}`).values=rows;
parts.getRange(`H7:H${6+rows.length}`).values=notes;
parts.getRange(`D7:D${6+rows.length}`).format.numberFormat='0';
parts.getRange(`D7:E${6+rows.length}`).format.horizontalAlignment='center';
for(let r=7;r<=6+rows.length;r+=2)parts.getRange(`A${r}:F${r}`).format.fill='#F0F3F6';
parts.getRange('B1:B38').format.columnWidth=39;
parts.getRange('C1:C38').format.columnWidth=28;
parts.getRange('D1:D38').format.columnWidth=10;
parts.getRange('E1:E38').format.columnWidth=10;
parts.getRange('F1:F38').format.columnWidth=17;
parts.getRange('H1:H38').format.columnWidth=99;
parts.getRange('A28').values=[['J1: styki CPU86 są częścią PCB. Zworki i punkty pomiarowe nie wymagają zakupu elementów.']];
parts.getRange('A29').values=[['J3/J5: ilość 0 oznacza opcję montażu. AMS1117: 1 szt. na PCB, można użyć własnego zapasu.']];
parts.getRange('A31').values=[['Źródło: końcowy schemat i PCB PISTORM_X_SMD2000_BETA, rewizja 2.0.']];
parts.getRange('A32').values=[['U4: CY62177ESL-55ZXI; zgodna wartość na schemacie, PCB, w BOM i modelu.']];
parts.getRange('A33').values=[['Fizyczne 4 MiB SRAM; archiwalny kod RAM_AUTOCONFIG wybiera obszar 2 MiB. Nowy wsad wymaga przygotowania.']];
parts.getRange('A35').values=[['Kody LCSC w plikach JLCPCB pozostawiono puste do doboru dokładnej części w katalogu wykonawcy.']];
parts.freezePanes.freezeRows(6);

jump.getRange('A4').values=[['Ustawienia do montażu wariantu BETA; wszystkie pola zworek na gołej PCB są otwarte.']];
jump.getRange('A4').format.font={...font,italic:true};
jump.getRange('A6:F6').values=[['Zworka','Sygnał','DIP64','SLOT86','Stan BETA','Drugi koniec']];
jump.getRange('A6:F6').format=hdr;
const jt=[
 ['JP2','FC0',28,31,'OTWARTA','TP1 / FC0_AUX'],
 ['JP3','FC1',27,33,'OTWARTA','TP2 / FC1_AUX'],
 ['JP4','FC2',26,35,'OTWARTA','TP3 / FC2_AUX'],
 ['JP5','BERR',22,46,'OTWARTA','TP4 / BERR_AUX'],
 ['JP6','BG',11,64,'ZALUTOWAĆ','U1.77 / BG_CORE'],
 ['JP7','BGACK',12,62,'OTWARTA','U1.76 / OPT_PIN'],
 ['JP8','BR',13,60,'ZALUTOWAĆ','U1.74 / BR_CORE'],
 ['JP9','BOSS',null,20,'OTWARTA','GND'],
 ['JP10','OVR',null,17,'OTWARTA','U1.76 / OPT_PIN']
];
jump.getRange('A7:F15').values=jt;
jump.getRange('B1:B38').format.columnWidth=16;
jump.getRange('C1:D38').format.columnWidth=12;
jump.getRange('E1:E38').format.columnWidth=19;
jump.getRange('F1:F38').format.columnWidth=27;
jump.getRange('H1:H38').format.columnWidth=88;
jump.getRange('C7:E15').format.horizontalAlignment='center';
for(let r=7;r<=15;r+=2)jump.getRange(`A${r}:F${r}`).format.fill='#F0F3F6';
for(const r of [11,13])jump.getRange(`E${r}`).format={fill:'#FBE2B4',font:{...font,bold:true}};
jump.getRange('H7').values=[['JP2–JP5 prowadzą tylko do punktów AUX. Nie są podłączone do CPLD.']];
jump.getRange('H11').values=[['JP6 i JP8 zamknąć lutem, aby odtworzyć połączenia X500 BETA.']];
jump.getRange('H12').values=[['JP7 i JP10: zamknąć najwyżej jedną, zgodnie z funkcją wsadu.']];
jump.getRange('H12').format.font={...font,bold:true,color:'#9B341B'};
jump.getRange('H14').values=[['JP9 nie rozłącza linii E i nie wybiera samodzielnie drugiego procesora.']];
jump.getRange('A18').values=[['Numery DIP64 i SLOT86 opisują różne złącza. Pin 1 GPIO również ma osobną numerację.']];
jump.getRange('A20').values=[['Źródło: schemat REV.2.0 oraz Dokumentacja/ELEKTRONIKA_I_ZWORKI_PL.txt.']];
jump.getRange('A22').values=[['Nie stosować ustawień i wsadów ALFA jako zamiennika konfiguracji BETA.']];
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Części!A6:F12',include:'values,formulas',tableMaxRows:7,tableMaxCols:6,maxChars:2000})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},maxChars:1500})).ndjson);
for(const [sheetName,range,name] of [['Części','A1:H35','BOM'],['Zworki','A1:H23','ZWORKI']]){
  const blob=await wb.render({sheetName,range,scale:1.5,format:'png'});
  await fs.writeFile(path.join(outputDir,`${name}_PREVIEW.png`),new Uint8Array(await blob.arrayBuffer()));
}
const filename='PISTORM_X_SMD2000_BETA_REV2_0_BOM.xlsx';
const out=await SpreadsheetFile.exportXlsx(wb);await out.save(path.join(outputDir,filename));
if(path.resolve(outputDir)!==path.resolve(root,'BOM')){
  await fs.copyFile(path.join(outputDir,filename),path.join(root,'BOM',filename));
}
console.log(JSON.stringify({file:path.join(root,'BOM',filename),nativePCB:input.pcb_sha256,parts:rows.length,jumpers:jt.length}));
