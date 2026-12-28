from pathlib import Path
import openpyxl as o,xlsxwriter as x
root=Path(__file__).parent
def sheet(i):return o.load_workbook(root/f'WMT B3.{i}.xlsx',data_only=True).worksheets[0]
a,b=sheet(2),sheet(3)
out=root/'WMT B3.4.xlsx'
assert not out.exists()
with x.Workbook(out) as w:
 s=w.add_worksheet('August prior');s.set_column('A:A',43);s.set_column('B:D',17);s.freeze_panes(1,1)
 h=w.add_format({'bg_color':'#153751','font_color':'white','bold':True});n=w.add_format({'num_format':'#,##0.00'});pct=w.add_format({'num_format':'0.00%'})
 s.write_row(0,0,['FY25 retrospective | USD millions','Low','Base','High'],h)
 s.write_column('A2',['Sales | B3.2','Revenue | B3.2','EBIT | B3.3','Tax proxy | H1 effective','Capex / sales | August midpoint','NOPAT','D&A proxy | FY24 intensity','Capex','Change in trade working capital','Full-year FCFF','FCFF at 3% capex','FCFF at 3.5% capex'])
 s.write_column('A15',['B3.1 | FY24 revenue','D&A incl. accretion','Inventory','Receivables','Accounts payable','H1 FY25 tax','H1 FY25 pretax profit'])
 s.write_column('B15',[648125,11853,54892,8796,56812,3230,13248],n)
 for c in 'BCD':
  sales,rev,ebit=a[c+'15'].value,a[c+'17'].value,b[c+'12'].value
  assert rev==b[c+'3'].value
  s.write_column(c+'2',[sales,rev,ebit],n);s.write(c+'6',.0325,pct)
  tax=3230/13248;profit=ebit*(1-tax);da=rev*11853/648125;wc=(rev/648125-1)*(54892+8796-56812);pre=profit+da-wc
  s.write_formula(c+'5','=$B$20/$B$21',pct,tax)
  for i,(f,v) in enumerate(zip(['@4*(1-@5)','@3*$B$16/$B$15','@2*@6','(@3/$B$15-1)*($B$17+$B$18-$B$19)','@7+@8-@9-@10','@11+@9-@2*3%','@11+@9-@2*3.5%'],[profit,da,sales*.0325,wc]+[pre-sales*k for k in (.0325,.03,.035)]),7):s.write_formula(c+str(i),'='+f.replace('@',c),n,v)
 s.write('A23','Assume FY24 trade balances scale with revenue; other operating balances held flat.')
 s.write('A24','Full year only. Model remaining cash flows separately for November valuation.')
 s.write_url('A25','https://www.sec.gov/Archives/edgar/data/104169/000010416924000131/earningsreleasefy25q2.htm',string='August outlook | capex range')
t=sheet(4)
for c in 'BCD':
 v=t[c+'11'].value;assert abs(v-(t[c+'4'].value*(1-3230/13248)+11853+(11853-6876)*(t[c+'3'].value-648125)/648125-.0325*t[c+'2'].value))<1e-6
 assert t[c+'13'].value<v<t[c+'12'].value;print(c,[round(t[c+str(i)].value/1000,2) for i in (11,12,13)])
