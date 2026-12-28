import os,json,hashlib,zipfile,sys
from pathlib import Path
from gap_event_prices import validate_saved
from gap_event_returns import price

def gap(m,l,u):return m-min(max(m,l),u)

def check_guidance():
 from datetime import datetime
 from gap_evidence import exhibit
 from gap_guidance import compare_walmart_sales
 try:
  prior=exhibit(2,'000010416924000131','2024-08-15T06:59:32-04:00')
 except (OSError,UnicodeError) as exc:
  raise ValueError('missing or unreadable prior guidance') from exc
 try:
  current=exhibit(3,'000010416924000170','2024-11-19T06:59:42-05:00')
 except (OSError,UnicodeError) as exc:
  raise ValueError('missing or unreadable current guidance') from exc
 result=compare_walmart_sales(prior,current,datetime.fromisoformat('2024-11-19T09:30:00-05:00'))
 if result.get('change')=='unknown':
  raise ValueError('prior guidance or current guidance unavailable: '+result['reason'])
 if result['prior']['range_pct']!=['3.75','4.75'] or result['current']['range_pct']!=['4.8','5.1']:
  raise ValueError('guidance does not match frozen Walmart case')

def replay(key):
 check_guidance()
 z=Path(__file__).resolve().parents[1] / 'walmart/model/freeze_b37.zip'
 if hashlib.sha256(z.read_bytes()).hexdigest()!='dce34ee704a14ec373f049b3c4991025cd8ac7a8ce94ec76ab05f83d52b3a28e':raise ValueError('freeze mismatch')
 with zipfile.ZipFile(z) as f:m=json.loads(f.read('manifest.json'))
 d=json.loads((Path(os.environ['LOCALAPPDATA'])/'GapWatch/B2-private/WMT-20261225T153754508161Z.json').read_bytes());r=d['selected'];clock=d['clock']
 if clock['event']!='2024-11-19T06:59:42-05:00' or m['event_id']!='WMT-'+clock['event'][:10]:raise ValueError('event mismatch')
 for k in ('C0',key):
  for sym in ('WMT','SPY'):validate_saved(r[k][sym],k,clock[k])
 a,b=[float(100*(price(r,key,s)/price(r,'C0',s)-1)) for s in ('WMT','SPY')]
 return a,b,m

def show(key):
 a,b,m=replay(key)
 print(key,'raw WMT %, SPY %, spread pp:',a,b,a-b)
 reason=assumption_block(m)
 if key=='D1' and not reason:print('Raw distance only (pp):',gap(a-b,m['L'],m['U']))
 print('WITHHELD: '+reason+'Historical readiness and mixed news unresolved. Persistence drives the scenario range.')

def assumption_block(m):
 # Approval must be explicit in the digest-pinned manifest, never inferred from tests.
 if m.get('assumptions_approved') is not True or not m.get('reviewer') or 'no independent' in m['reviewer'].lower() or 'pending' in m.get('scope','').lower():
  return 'unsupported valuation assumptions: no independent approval of hurdle and cash flow timing. '
 return '' 
if __name__=='__main__':
 try:show({'morning':'morning','close':'D1'}[sys.argv[1]])
 except (IndexError,KeyError,ArithmeticError,ValueError,OSError,TypeError) as exc:sys.exit('WITHHELD: '+str(exc))
