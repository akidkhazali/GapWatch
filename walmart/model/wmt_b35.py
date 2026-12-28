from pathlib import Path
import openpyxl as o, subprocess, tempfile, os
from openpyxl.styles import Font,PatternFill
root=Path(__file__).parent
out=root/'WMT B3.5.xlsx'
assert not out.exists()
f=o.load_workbook(root/'WMT B3.4.xlsx',data_only=True).worksheets[0]
w=o.Workbook();s=w.active;s.title='November prior';s.freeze_panes='B2'
s.append(['18 Nov 2024 | USD millions','Low','Base','High'])
for label,val in [('Discount rate | assumed',.08),('FY26-30 growth | assumed',.04),('Terminal growth | assumed',.025),('Net debt incl finance leases',38190),('NCI incl redeemable',6142+207),('Diluted shares (millions)',8082),('Days remaining','=DATE(2025,1,31)-DATE(2024,11,18)')]:s.append([label,val])
s.append(['FY25 FCFF | B3.4 snapshot']+[f[c+'11'].value for c in 'BCD'])
for label,expr in [('FY25 remaining | uniform','@9*$B$8/366')]+[(f'FY{25+i} FCFF',f'@9*(1+$B$3)^{i}') for i in range(1,6)]+[('PV of explicit flows','(@10+NPV($B$2,@11:@15))/(1+$B$2)^($B$8/365)'),('PV of terminal value','IF(OR($B$2<=$B$4,$B$4<=-1,$B$2<=0),NA(),@15*(1+$B$4)/($B$2-$B$4)/(1+$B$2)^(5+$B$8/365))'),('Enterprise value','@16+@17'),('Equity value','@18-$B$5-$B$6'),('USD per share','IF(OR(@19<=0,$B$7<=0),NA(),@19/$B$7)'),('Terminal share of EV','@17/@18')]:s.append([label]+['='+expr.replace('@',c) for c in 'BCD'])
for col in 'ABCD':s.column_dimensions[col].width=40 if col=='A' else 17
for row in s.rows:
 for cell in row:
  if cell.row in (1,20):cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='174663')
  if cell.column>1:cell.number_format='0.00%' if cell.row in (2,3,4,21) else '#,##0.00'
for text in ['Retrospective, not frozen. Shared assumptions in B2:B8. Year-end cash flows.','8% nominal USD hurdle, not measured WACC. 4% approximates August sales growth at stable conversion.','2.5% mature nominal growth assumes slower expansion. Uniform stub ignores holiday seasonality.','B3.1: July debt less cash and book NCI; H1 diluted average shares. No balance roll-forward.']:s.append([text])
with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as tmp:
 path=Path(tmp)/'prior.xlsx';w.save(path)
 subprocess.run(['powershell.exe','-NoProfile','-Command',f"""$ErrorActionPreference='Stop';$e=New-Object -ComObject Excel.Application;try{{$e.DisplayAlerts=$false;$b=$e.Workbooks.Open('{path}',0,$false);$e.CalculateFullRebuild();$b.Save();$s=$b.Worksheets.Item(1);$v=$s.Range('C20').Value2;$s.Range('B2').Value2=0.09;$e.CalculateFull();if($s.Range('C20').Value2 -ge $v){{throw 'rate test'}};$s.Range('C20').Value2;$b.Close($false)}}finally{{$e.Quit()}}"""],check=True)
 t=o.load_workbook(path,data_only=True).worksheets[0]
 for c in 'BCD':
  a=f[c+'11'].value;ev=(a*74/366+sum(a*(1.04/1.08)**i for i in range(1,6))+a*(1.04/1.08)**5*1.025/.055)/1.08**(74/365)
  assert abs((ev-38190-6142-207)/8082-t[c+'20'].value)<1e-6
  print(c,[round(t[c+str(i)].value,4) for i in (18,19,20,21)])
 out.write_bytes(path.read_bytes())
