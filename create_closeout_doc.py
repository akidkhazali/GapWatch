from docx import Document
from docx.shared import Pt
from pathlib import Path
src=Path(r'C:/Users/akid2/OneDrive/Documents/Career/MyProjects/GapWatch/md files/GapWatch_Master_Progress_Tracker.docx')
out=src.with_name('GapWatch_Master_Progress_Tracker_28Dec2026.docx')
d=Document(src)
d.add_page_break()
d.add_heading('Session Closeout — 28 December 2026', level=1)
d.add_paragraph('B5 work is paused at a documented feasibility stop. The sandbox replay is complete, but the formal historical evaluation is not complete.')
d.add_heading('Completed', level=2)
for x in ['Reproduced four saved guidance classifications: BBY cut (−$350M), ULTA cut (−$450M), DKS unchanged and FIVE cut (−$65M).','Verified FIVE’s July disclosure was quarterly guidance, not an annual baseline replacement.','Preserved collection01 and used a separate sandbox replay.','Verified missing-prior and wrong-period controls withhold rather than produce false classifications.','Verified 20 XNYS sessions per case, terminal pagination, timestamps, volume and price bounds.','Checked corporate actions; DKS had a $1.10 cash dividend overlapping D20, so D20 remains withheld.']:
 d.add_paragraph(x,style='List Bullet')
d.add_heading('Sandbox price diagnostics', level=2)
for x in ['BBY: −3.535 percentage points versus SPY','ULTA: +4.151 percentage points versus SPY','DKS: −4.353 percentage points versus SPY','FIVE: +20.763 percentage points versus SPY']:
 d.add_paragraph(x,style='List Bullet')
d.add_heading('Status', level=2)
t=d.add_table(rows=1, cols=2);t.style='Table Grid';t.rows[0].cells[0].text='Phase';t.rows[0].cells[1].text='Status'
for a,b in [('B1 Guidance change','Walmart pilot demonstrated'),('B2 Market path','Walmart pilot demonstrated'),('B3 Business model','Frozen prototype'),('B4 Reviewed replay','Independent reader review pending'),('B5 Historical evaluation','Formal study incomplete; feasibility stop'),('B5 sandbox replay','Passed narrow four-case workflow test'),('B6 Prospective pilot','Not started')]:
 c=t.add_row().cells;c[0].text=a;c[1].text=b
d.add_heading('Decision and next step', level=2)
d.add_paragraph('Stop expanding B5 for now. Complete the B4 independent reader review using B4-Reader.txt. Keep Walmart withheld, alerts off and formal B5 outcomes closed. The blocker is collection completeness and event timing, not guidance arithmetic.')
d.add_heading('Saved artifacts', level=2)
for x in ['md files/progress/28Dec-Session-Closeout.md','md files/progress/28Dec-B5-Four-Case-Feasibility.md','md files/progress/28Dec-B5-Sandbox-Price-Verified.md','C:/Users/akid2/AppData/Local/GapWatch/B5-pilot/collection01-sandbox-repaired/']:
 d.add_paragraph(x,style='List Bullet')
d.save(out)
print(out)
