from pathlib import Path
import openpyxl as o,xlsxwriter as x
root=Path(__file__).parent
src=o.load_workbook(root/'WMT B3.1.xlsx').active
out=root/'WMT B3.2.xlsx'
assert not out.exists()
w=x.Workbook(out);s=w.add_worksheet('Retrospective FY25');s.set_column('A:A',41);s.set_column('B:D',17);s.freeze_panes(1,1)
h=w.add_format({'bg_color':'#153751','font_color':'white','bold':True});n=w.add_format({'num_format':'#,##0.00'});pct=w.add_format({'num_format':'0.00%'})
s.write_row(0,0,['August prior | USD millions','Low','Midpoint','High'],h)
for i,label in enumerate(['FY24 net sales [1] B317','H1 FY25 reported sales [1] B318','H1 FY25 CC sales [2]','Q2 CC less reported [2]','FY24 membership and other [1] B251','H1 FY24 other [1] B250','H1 FY25 other [1] B252','H2 FX: quarters at Q2 dollar impact','H2 other income growth assumption','FY25 CC growth [2]','CC net sales','H1 FX contribution','H2 FX contribution','Reported net sales','Membership and other income','Reported revenue estimate'],1):s.write(i,0,label)
a,b,c,d,e=[src[f'B{i}'].value for i in [317,318,251,250,252]]
for i,v in enumerate([a,b,327637,317,c,d,e,2,0],1):s.write(i,1,v,pct if i==9 else n)
for j,(col,g) in enumerate(zip('BCD',[.0375,.0425,.0475]),1):
 if j==2:s.write_formula('C11','=(B11+D11)/2',pct,g)
 else:s.write(10,j,g,pct)
 cc=a*(1+g);fx=b-327637;other=e+c-d;net=cc+fx-634
 vals=[cc,fx,-634,net,other,net+other];print(col,vals)
 assert abs(b+(cc-327637)-317*2+e+(c-d)-vals[-1])<1e-6
 for i,(f,v) in enumerate(zip(['=$B$2*(1+@11)','= $B$3-$B$4','=-$B$5*$B$9','=SUM(@12:@14)','=$B$8+($B$6-$B$7)*(1+$B$10)','= @15+@16'],vals),12):s.write_formula(col+str(i),f.replace('@',col).replace(' ',''),n,v)
s.write('A19','H2 assumptions: repeat Q2 FX drag twice; other income flat year over year. Not company guidance.')
s.write('A20','Shared inputs in B2:B10. Range varies only constant-currency sales growth. Not frozen.')
s.write('A21','[1] WMT B3.1.xlsx | SEC Companyfacts, FY24 and July 10-Q')
s.write_url('A22','https://www.sec.gov/Archives/edgar/data/104169/000010416924000131/earningsreleasefy25q2.htm',string='[2] Walmart | 15 Aug 2024 | Outlook and Constant Currency tables')
w.close();t=o.load_workbook(out,data_only=True).active
assert all(abs(t[f'{col}17'].value-(642637*(1+g)+68-634+5977))<1e-6 for col,g in zip('BCD',[.0375,.0425,.0475]))
print(out)
