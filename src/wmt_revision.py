"""Post-release only: reviewed WMT FY25 Markdown extracts, not analyst consensus."""
import hashlib, json, re
from decimal import Decimal
from pathlib import Path
from gap_vintage import screen, REVIEWED, CUTOFF, stamp

ROOT = Path(__file__).parent / 'tests' / 'fixtures'
DIGEST = '84569dcfa52b91bac69ba3d3f47552b71ccdf133f9c7ba9995d5d42809f98ca6'


def cells(line):
    return [s.strip() for s in line.split('|')]


def ranges(table, header):
    head, *rows = map(cells, table.splitlines())
    col = head.index(header)
    result = {}
    for label, key in [('net sales (cc)', 'sales_cc_pp'), ('adj. operating income (cc)', 'adj_income_cc_pp'), ('adjusted eps', 'adj_eps_usd')]:
        matches = [row for row in rows if any(c.lower().removeprefix('consolidated ') == label for c in row)]
        if len(matches)!=1 or head.count(header)!=1:
            raise ValueError('Missing or ambiguous basis')
        pattern = r'\$([0-9]+\.\d+) to \$([0-9]+\.\d+)' if key.endswith('usd') else r'Increase ([0-9]+\.\d+)% to ([0-9]+\.\d+)%'
        match = re.fullmatch(pattern, matches[0][col])
        if not match:
            raise ValueError('Invalid range')
        low, high = map(Decimal, match.groups())
        if low > high:
            raise ValueError('Reversed range')
        result[key] = (low, high)
    return result


def report(root=ROOT):
    out: dict = dict(status='WITHHELD', annual_consensus=None, market_implied=None, surprise=None,
               reason='No verified matched consensus or price-implied baseline', FY25=None, Q3_revenue_usd_m=None)
    try:
        raw = (root/'wmt_sec_nov.json').read_text(encoding='utf8')
        if hashlib.sha256(raw.encode()).hexdigest()!=DIGEST:
            raise ValueError('Changed event')
        event = json.loads(raw)
        if not stamp(CUTOFF)<stamp(event['accepted'])<=stamp('2024-11-19T07:00:00-05:00'):
            raise ValueError('Wrong event window')
        rows = list(map(cells,event['actual'].splitlines()))
        col = rows[0].index('Three Months Ended')
        if rows[2][col]!='2024' or rows[-1][1]!='Total revenues':
            raise ValueError('Quarter mismatch')
        out.update(Q3_revenue_usd_m=int(rows[-1][col].replace(',','')),event=event['url'])
        prior = json.loads((root/'wmt_sec_aug.json').read_text(encoding='utf8'))
        approved, audit = screen(prior,REVIEWED)
        old = ranges(approved['0'],'FY 2025 (updated)')
        if old!=ranges(event['guidance'],'FY 2025 as of Aug. 15, 2024'):
            raise ValueError('Prior conflict')
        new = ranges(event['guidance'],'FY 2025 as of Nov. 19, 2024')
        out['prior'] = audit[0]['url']
        out['FY25'] = {key:dict(aug=old[key],nov=pair,delta=(sum(pair)-sum(old[key]))/2,
                                width_change=pair[1]-pair[0]-old[key][1]+old[key][0]) for key,pair in new.items()}
    except (ValueError,KeyError,IndexError,TypeError,OSError,AttributeError):
        out['revision_error']='Missing, changed or incompatible evidence'
    return out


if __name__=='__main__':
    print(json.dumps(report(),default=str,indent=2))
