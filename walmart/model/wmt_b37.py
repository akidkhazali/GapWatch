import openpyxl as xl,os,tempfile,subprocess,datetime,json,hashlib,zipfile
from pathlib import Path
if not __debug__: raise RuntimeError('Assertions required')
os.chdir(Path(__file__).parent)
out=Path('freeze_b37.zip');assert not out.exists()
books=[f'WMT B3.{i}.xlsx' for i in range(1,7)]
files={n:Path(n).read_bytes() for n in books+[f'wmt_b3{i}.py' for i in range(2,8)]}
with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as d:
 for n in books: (Path(d)/n).write_bytes(files[n])
 subprocess.run(['powershell.exe','-NoProfile','-Command',f"""$ErrorActionPreference='Stop';$e=New-Object -ComObject Excel.Application;try{{$e.DisplayAlerts=$false;$e.AutomationSecurity=3;foreach($i in 2..6){{$b=$e.Workbooks.Open(('{d}\WMT B3.'+$i+'.xlsx'),0,$false);$e.CalculateFullRebuild();$b.Save();if($i -eq 6){{$s=$b.Worksheets.Item(1);$a=$b.Worksheets.Item(2);$s.Range('C2').Formula='=B2';$s.Range('C3').Formula='=B3';$e.CalculateFull();foreach($c in 'B21','C21','D21'){{if($s.Range($c).Value2 -ne 0){{throw 'identity'}}}};foreach($g in 0.08,0.09,-1.0){{$a.Range('B4').Value2=$g;$e.CalculateFull();if($s.Range('C21').Text -ne '#N/A'){{throw 'growth'}}}};$a.Range('B4').Value2=0.025;$a.Range('B5').Value2=9999999.0;$e.CalculateFull();if($s.Range('C21').Text -ne '#N/A'){{throw 'equity'}}}};$b.Close($false)}}}}finally{{$e.Quit()}}"""],check=True)
 a,b,c,f,v,r=[xl.load_workbook(Path(d)/n,data_only=True).worksheets[0] for n in books]
 rows=list(a.values)[1:];assert len(rows)==377 and all(x[5]<'2024-11-19' for x in rows)
 def fact(k,end='2024-01-31'):
  val,=[x[1] for x in rows if x[0]==k and x[4]==end];return val
 assert fact('RevenueFromContractWithCustomerExcludingAssessedTax')==642637 and fact('Revenues')==648125
 assert fact('DepreciationAmortizationAndAccretionNet')==11853 and fact('InventoryNet')+fact('ReceivablesNetCurrent')-fact('AccountsPayableCurrent')==6876
 def july(k):return fact(k,'2024-07-31')
 assert sum(map(july,'ShortTermBorrowings LongTermDebtCurrent LongTermDebtNoncurrent FinanceLeaseLiabilityCurrent FinanceLeaseLiabilityNoncurrent'.split()))-july('CashAndCashEquivalentsAtCarryingValue')==38190
 assert july('MinorityInterest')+july('RedeemableNoncontrollingInterestEquityCarryingAmount')==6349 and july('WeightedAverageNumberOfDilutedSharesOutstanding')==8082
 def calc(g,h):
  sales=642637*(1+g)-566;rev=sales+5977;ebit=27100*(1+h)-254
  return rev,ebit,ebit*10018/13248+11853+(rev-648125)*4977/648125-sales*.0325
 def value(x,y,weights):
  flows=[(x+(y-x)*w)*1.04**i for i,w in enumerate(weights,1)]
  flows[-1]+=flows[-1]*1.025/.055
  return ((y*74/366+sum(z/1.08**i for i,z in enumerate(flows,1)))/1.08**(74/365)-44539)/8082
 errors=[]
 def check(s,k,z,tol=1e-6):
  diff=abs(s[k].value-z);assert diff<tol,(s.title,k,s[k].value,z);errors.append(diff)
 for col,g,h in zip('BCD',[.0375,.0425,.0475],[.065,.0725,.08]):
  rev,ebit,x=calc(g,h);check(b,col+'17',rev);check(c,col+'12',ebit);check(f,col+'11',x);check(v,col+'20',value(x,x,[1]*5))
 x=calc(.0425,.0725)[2];y=calc(.0495,.08875)[2];prior=value(x,x,[1]*5);results=[]
 for col,weights in zip('BCD',[[0]*5,[.8,.6,.4,.2,0],[1]*5]):
  new=value(x,y,weights);change=new/prior-1;check(r,col+'19',prior);check(r,col+'20',new);check(r,col+'21',change,1e-9);results.append(change*100)
 check(r,'B22',min(results)/100,1e-9);check(r,'C22',max(results)/100,1e-9)
 meta=dict(version='WMT-B3.7-v1',event_id='WMT-2024-11-19',valuation_date='2024-11-18',reviewer='Hermes AI self-review; no independent human approval',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision_percent=dict(zip(['temporary','base','persistent'],results)),L=min(results),U=max(results),checks=len(errors),max_abs_error=max(errors),tests='Excel full rebuild; Python absolute tolerance 1e-6 monetary, 1e-9 fractional; identity, invalid growth and equity passed',scope='Retrospective guidance only. Fixed 8% assumed hurdle, 4% growth then 2.5%, July claims, H1 shares, uniform 74-day stub ignores seasonal cash flows. Not WACC or full news valuation. Withhold publication pending mixed-news and assumption review.',sha256={k:hashlib.sha256(z).hexdigest() for k,z in files.items()})
 with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as archive:
  for k,z in files.items():archive.writestr(k,z)
  archive.writestr('manifest.json',json.dumps(meta,indent=2))
 with zipfile.ZipFile(out) as archive:
  m=json.loads(archive.read('manifest.json'));assert m==meta and all(hashlib.sha256(archive.read(k)).hexdigest()==h for k,h in m.pop('sha256').items());print(m)
 print(out.resolve(),hashlib.sha256(out.read_bytes()).hexdigest())
