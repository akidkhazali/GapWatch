from pathlib import Path
import openpyxl as o, tempfile,subprocess,os
from openpyxl.styles import Font,PatternFill
root=Path(__file__).parent
out=root/'WMT B3.6.xlsx'
assert not out.exists()
w=o.load_workbook(root/'WMT B3.5.xlsx');s=w.create_sheet('Revision',0);w.active=0
s.append(['18 Nov 2024 | retrospective','August','November'])
s.append(['Sales growth CC midpoint','=(3.75%+4.75%)/2','=(4.8%+5.1%)/2'])
s.append(['Adjusted EBIT CC midpoint','=(6.5%+8%)/2','=(8.5%+9.25%)/2'])
s.append(['Incremental sales USD m','=(C2-B2)*642637'])
s.append(['FY25 FCFF change | B3.4 rates','=(C3-B3)*27100*(1-3230/13248)+B4*((11853-6876)/648125-3.25%)'])
s.append(['Retention of uplift','Temporary','Base','Persistent'])
for i in range(6):s.append([f'FY{25+i}',int(i==0),1-i/5,1])
a="'November prior'!"
for label,formula in [('PV of change USD m','($B$5*@7*~B8/366+NPV(~B2,@14:@18)+@18*(1+~B4)/(~B2-~B4)/(1+~B2)^5)/(1+~B2)^(~B8/365)')]+[(f'FY{25+i} change',f'$B$5*@{7+i}*(1+~B3)^{i}') for i in range(1,6)]+[('Old USD/share','~C20'),('New USD/share','@19+@13/~B7'),('Revision','@20/@19-1')]:s.append([label]+['='+formula.replace('@',c).replace('~',a) for c in 'BCD'])
s.append(['L / U | scenario bounds','=MIN(B21:D21)','=MAX(B21:D21)'])
s.append(['Guidance only. Fixed FX, other income, adjustments and B3.4 ratios. Not frozen.'])
s.append(['Only row C of prior scenarios (midpoint column C) used. FY30 retention continues into perpetuity.'])
s.append(['https://www.sec.gov/Archives/edgar/data/104169/000010416924000170/earningsreleasefy25q3.htm'])
s.freeze_panes='B2'
for c in 'ABCD':s.column_dimensions[c].width=38 if c=='A' else 18
for row in s.rows:
 for cell in row:
  if cell.row in (1,6,21):cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='164565')
  if cell.column>1:cell.number_format='0.0000%' if cell.row in (2,3,7,8,9,10,11,12,21,22) else '#,##0.0000'
with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as tmp:
 path=Path(tmp)/'model.xlsx';w.save(path)
 subprocess.run(['powershell.exe','-NoProfile','-Command',f"""$ErrorActionPreference='Stop';$e=New-Object -ComObject Excel.Application;try{{$e.AutomationSecurity=3;$e.DisplayAlerts=$false;$b=$e.Workbooks.Open('{path}',0,$false);$e.CalculateFullRebuild();$b.Save();$s=$b.Worksheets.Item(1);$s.Range('C2').Formula='=B2';$s.Range('C3').Formula='=B3';$e.CalculateFull();foreach($c in 'B21','C21','D21'){{if($s.Range($c).Value2 -ne 0){{throw 'identity'}}}}}}finally{{if($b){{$b.Close($false)}};$e.Quit()}}"""],check=True)
 t=o.load_workbook(path,data_only=True).worksheets[0]
 delta=27100*.01625*10018/13248+642637*.007*(4977/648125-.0325)
 old=o.load_workbook(root/'WMT B3.5.xlsx',data_only=True).worksheets[0]['C20'].value
 for c,weights in zip('BCD',[[0]*5,[.8,.6,.4,.2,0],[1]*5]):
  k=1.04/1.08;pv=delta*(74/366+sum(v*k**i for i,v in enumerate(weights,1))+weights[-1]*k**5*1.025/.055)/1.08**(74/365)
  new=old+pv/8082;assert abs(new-t[c+'20'].value)<1e-6 and abs(new/old-1-t[c+'21'].value)<1e-9
  print(c,round(old,4),round(new,4),format(new/old-1,'.4%'))
 print(delta,t['B22'].value,t['C22'].value);out.write_bytes(path.read_bytes())
