"""WMT Q3 FY25: reviewed SEC exhibit Markdown, not a live EDGAR client."""
import hashlib, json
from pathlib import Path
from gap_vintage import stamp

SOURCE=Path(__file__).parent/'tests/fixtures/wmt_q3_statements.md'
ACCEPTED='2024-11-19T06:59:42-05:00'
DIGEST='f5fd7f7aad2b251f632dd273e9c318ceb65f2b01b91340b36f182797dd3008f9'


def retrieve(asof, text=None):
    if stamp(asof)<stamp(ACCEPTED):
        raise ValueError('Before filing acceptance')
    if text is None:
        text=SOURCE.read_text(encoding='utf8')
    if hashlib.sha256(text.encode()).hexdigest()!=DIGEST:
        raise ValueError('Unreviewed statement version')
    # Positions relative to the pinned exhibit extract; first numeric column only.
    rows=text.splitlines()
    periods={'Q3':[206,207,208,210,211,212], 'Oct31':[247,248,249,251,258,263,289], '9M':[315,318]}
    data={}
    for period, positions in periods.items():
        data[period]={}
        for position in positions:
            name,value,*_= [x.strip() for x in rows[position-198].split('|') if x.strip() not in ('','$')]
            data[period][name]=int(value.replace(',','').replace('(','-').replace(')',''))
    return dict(issuer='WMT',end='2024-10-31',accepted=ACCEPTED,asof=asof,
                source='https://www.sec.gov/Archives/edgar/data/104169/000010416924000170/earningsreleasefy25q3.htm',index='https://www.sec.gov/Archives/edgar/data/104169/000010416924000170/0000104169-24-000170-index.html',extract_sha256=DIGEST,usd_m=data)


if __name__=='__main__':
    print(json.dumps(retrieve('2024-11-19T07:00:00-05:00'),indent=2))
