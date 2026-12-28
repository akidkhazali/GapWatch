from export_archive import request
import pandas as pd
bars={s:{} for s in ['SPY','WMT']}
for page in request('bars',dict(symbols='WMT,SPY',feed='sip',timeframe='1Day',start='2022-11-11',end='2024-11-16',adjustment='all',limit=10000)):
 for s,rows in page['bars'].items():
  for r in rows:bars[s][r['t'][:10]]=r['c']
a=pd.DataFrame(bars);a.index=pd.to_datetime(a.index);print(a.shape,a.isna().sum());x=a.resample('W-FRI').last().pct_change().dropna().tail(104);print(x.index[[0,-1]],x.cov().loc['WMT','SPY']/x.SPY.var())