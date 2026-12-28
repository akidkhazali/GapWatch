from itertools import product
from pathlib import Path
import csv

def run(shock=1,g=.025):
    tax=3230/13248
    equity=84.08*8048
    debt=38190+8811
    w=(equity*(.0443+.5628133682703137*.046)+debt*.0475*(1-tax))/(equity+debt)
    # Last fiscal Q4 share of CFO less capex; timing proxy only
    share=(1-(19014-14674)/(35726-20606))*74/92
    grid=[]
    for r,c,nwc,case in product([w-.01,w,w+.01],[.03,.0325,.035],[6876,6876+3322-28759,0],range(3)):
        if not -1<g<r: raise ValueError('terminal growth')
        def annual(sales,ebit):
            rev=sales+5977
            return ebit*(1-tax)+11853*rev/648125-c*sales-nwc*(rev/648125-1)
        old=annual(669383.0725,28810.75)
        delta=annual(669383.0725+4498.459*shock,28810.75+440.375*shock)-old
        def value(d):
            pv=share*(old+d)
            for t in range(1,6):
                weight=(0,1-t/5,1)[case]
                flow=(old+d*weight)*1.04**t
                pv+=flow/(1+r)**t
            pv+=flow*(1+g)/(r-g)/(1+r)**5
            return (pv/(1+r)**(74/365)-44539)/8082
        before,after=value(0),value(delta)
        if before<=0: raise ValueError('equity')
        grid.append([r,c,nwc,['temporary','fade','persistent'][case],share,before,after,100*(after/before-1)])
    return w,grid

if __name__=='__main__':
    w,grid=run();rev=[x[-1] for x in grid]
    print(w,grid[0][4],min(rev),max(rev),[x[-1] for x in grid if x[:3]==[w,.0325,6876]])
    with (Path(__file__).resolve().parents[1] / 'reports/WMT B4.1.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow('WACC capex NWC_USDm persistence stub_share prior_USD revised_USD revision_pct'.split());writer.writerows(grid)
    print('WITHHELD: no annual expectations, unresolved mixed news and timing')
