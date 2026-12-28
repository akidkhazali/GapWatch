from pathlib import Path
import openpyxl as o,xlsxwriter as x
root=Path(__file__).parent
r=o.load_workbook(root/'WMT B3.2.xlsx',data_only=True).active
out=root/'WMT B3.3.xlsx'
assert not out.exists()
with x.Workbook(out) as w:
 s=w.add_worksheet('August prior');s.set_column('A:A',44);s.set_column('B:D',16);s.freeze_panes(1,1)
 s.write_row(0,0,['Retrospective FY25 | USD millions','Low','Base','High'],w.add_format({'bg_color':'#153751','font_color':'white','bold':True}))
 n=w.add_format({'num_format':'#,##0.00'});pct=w.add_format({'num_format':'0.00%'})
 s.write_column('A2',['Adjusted CC growth','Revenue snapshot | B3.2 row 17','FY24 adjusted EBIT (rounded)','H1 adjusted CC EBIT','H1 reported EBIT','H2 FX: twice Q2 drag (assumption)','H2 additional charges (assumption)','FY25 adjusted CC EBIT','H2 adjusted CC EBIT','H2 reported EBIT estimate','FY25 reported EBIT estimate','Operating margin on total revenue'])
 for c,g in zip('BCD',[.065,.0725,.08]):
  rev=r[c+'17'].value;s.write(c+'2',g,pct);s.write_column(c+'3',[rev,27100,15001,14781,-34,0],n)
  adj=27100*(1+g);h2=adj-15001;ebit=h2-34+14781
  for i,(f,v) in enumerate(zip(['@4*(1+@2)','@9-@5','@10+@7-@8','@6+@11','@12/@3'],[adj,h2,h2-34,ebit,ebit/rev]),9):s.write_formula(c+str(i),'='+f.replace('@',c),pct if i==13 else n,v)
 s.write_url('A15','https://www.sec.gov/Archives/edgar/data/104169/000010416924000131/earningsreleasefy25q2.htm',string='Walmart | August 15, 2024 | Outlook & reconciliation')
 s.write('A16','H2 assumes two quarters of $17m FX drag and no new adjustments. Not company guidance.')
