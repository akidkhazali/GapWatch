"""Self-contained synthetic replay. No price file inputs."""
from pathlib import Path
import json
from gap_event_clock import timeline
from gap_event_returns import calculate


def stages():
    clock = timeline('2024-11-19T06:59:42-05:00')
    keys = ['C0','preopen_exclusive','morning','D1','D5','D20']
    rows = {}
    for key, stock, spy in zip(keys,[100,103,102,105,102.9,107.1],[100,101,100,101,102.01,104.03]):
        def point(price):
            if key in keys[1:3]:
                return {'bp':price-.01, 'ap':price+.01}
            return {'c':price}
        rows[key] = {'WMT':point(stock),'SPY':point(spy)}
    return [calculate(dict(clock=clock,selected=rows,synthetic=True),clock,clock[k],{'WMT':[], 'SPY':[]})
            for k in keys[1:]]


def render():
    return PAGE.replace('@DATA@',json.dumps(stages(), allow_nan=False))


PAGE = r"""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>GapWatch | Synthetic market response</title>
<style>
*{box-sizing:border-box}body{margin:4vh auto;padding:0 3%;max-width:1070px;background:#eef3f4;color:#123049;font:16px/1.5 'Segoe UI',sans-serif;font-variant-numeric:tabular-nums}
main{background:white;border-top:5px solid #007569;padding:clamp(14px,4vw,44px)}header,nav,.row,.head{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}header{letter-spacing:.12em;color:#00695e;font-weight:700;font-size:13px}mark{background:#fff0d2;color:#754700;padding:4px 9px;letter-spacing:0}
h1{font-size:clamp(26px,4vw,36px);margin:18px 0 2px;letter-spacing:-.03em}p{margin:4px 0 18px;color:#465d6e}select{padding:9px;font:inherit;background:white;border:1px solid #96abb5;color:inherit;min-height:44px}nav{padding:14px 0;border-block:1px solid #cad8df}label{font-weight:600}section{margin-top:16px}.row,.head{display:grid;grid-template-columns:1fr 1.5fr 1fr;gap:22px}.head{font-size:14px;font-weight:600;color:#43586a;padding-bottom:10px}.row{padding:11px 0;border-top:1px solid #e1e9ec}.row:hover{background:#f5faf9}small{display:block;color:#536978}.track{height:24px;position:relative;background:linear-gradient(90deg,transparent 49.7%,#b3c6cc 49.7% 50.3%,transparent 50.3%)}i{position:absolute;height:9px;top:8px;background:#007569}span{font-size:14px;white-space:nowrap}b{font-weight:650}.line{display:grid;grid-template-columns:auto 74px;text-align:right;align-items:center}.line:last-child i{background:#627d99}.diff i{background:#123049}.diff{font-weight:700}.pending{grid-column:2/4;color:#536978}aside{background:#edf6f4;padding:15px;margin-top:12px}details{margin-top:16px;color:#42596c}summary{cursor:pointer;font-weight:600}em{font-style:normal;color:#007569}
@media(max-width:670px){.row,.head{grid-template-columns:1fr 1fr;gap:8px}.row>div:first-child{grid-column:1/3}.head>div:first-child{display:none}.pending{grid-column:1/3}.line{display:block;text-align:left}.track{height:20px}.head{font-size:12px}small{display:inline;margin-left:6px}select{max-width:100%}}
</style><main><header>GAPWATCH / MARKET RESPONSE <mark>Synthetic data only</mark></header>
<h1>How did the stock move relative to SPY?</h1><p>Illustrative price returns, not Walmart results. Each bar starts at zero.</p>
<nav><label>Replay through &nbsp;<select id=stage><option>Pre-open</option><option>10:00 ET</option><option>D1 close</option><option>D5 close</option><option selected>D20 close</option></select></label><span>All times Eastern</span></nav>
<section aria-live=polite><div class=head><div>Observation window</div><div><em>Stock</em> / SPY (%)</div><div>Stock − SPY (pp)</div></div><div id=rows></div><aside id=note></aside></section>
<details><summary>How to read the chart</summary><p>Stock is the upper teal bar; SPY is the lower slate bar. The navy bar shows the difference in percentage points. Left of center is negative. Both charts span −5 to +5 in their own units.</p><p>Pre-open uses the last eligible midpoint before 09:30 ET. D1 is the first regular session after disclosure. D5 and D20 both start at the D1 close. The windows overlap; do not add them. Price returns exclude cash dividends. These simulated observations are available at their checkpoints by design.</p></details></main>
<script>
const stages=@DATA@, stage=document.querySelector('#stage');
const labels=[['Overnight','Prior close → pre-open'],['Opening','Pre-open → 10:00'],['First session','Prior close → D1 close'],['D5 follow-through','D1 close → D5 close'],['D20 follow-through','D1 close → D20 close']];
function bar(n,unit,name){return `<div class=line><div class=track><i style="left:${50+Math.min(n,0)*10}%;width:${Math.abs(n)*10}%"></i></div><span aria-label="${name} ${n} ${unit}">${n>0?'+':''}${n.toFixed(2)}${unit}</span></div>`}
function draw(){const index=stage.selectedIndex, data=Object.values(stages[index]);
document.querySelector('#rows').innerHTML=data.map((r,i)=>`<div class=row><div><b>${labels[i][0]}</b><small>${labels[i][1]}</small></div>`+(r.status?'<div class=pending>Pending</div>':`<div>${bar(r.stock_pct,'%','Stock')}${bar(r.benchmark_pct,'%','SPY')}</div><div class=diff>${bar(r.adjusted_pp,' pp','Difference')}</div>` )+'</div>').join('');
const n=data[index].adjusted_pp;document.querySelector('#note').textContent=`${labels[index][0]}: the stock ${n<0?'trailed':'beat'} SPY by ${Math.abs(n).toFixed(2)} percentage points.`}
stage.onchange=draw;draw();</script></html>"""

if __name__ == '__main__':
    (Path(__file__).resolve().parents[1] / 'reports/GapWatch - Market Response.html').write_text(render(),encoding='utf8')
