"""Only independently reviewed archive records belong in REVIEWED, never search metadata."""
from datetime import datetime
import hashlib, re
from gap_expectations import CUTOFF

# Fixed SEC accession: filing version time, NOT original news publication.
SEC_TIME = '2024-08-15T06:59:32-04:00'
REVIEWED = {'https://www.sec.gov/Archives/edgar/data/104169/000010416924000131/earningsreleasefy25q2.htm': dict(
    archive='https://www.sec.gov/Archives/edgar/data/104169/000010416924000131/0000104169-24-000131-index.html',
    published=SEC_TIME, updated=SEC_TIME, captured=SEC_TIME,
    basis='EDGAR acceptance proxy for immutable filing version; management guidance only',
    sha256='54c2c1367d265d3633c1db16091cf6b43afd1cb3781604b329c74b145d81a79e')}
LIMIT = datetime.fromisoformat(CUTOFF)


def stamp(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)',value):
        raise ValueError
    return datetime.fromisoformat(value)


def screen(state, reviewed):
    accepted, audit = {}, []
    for i,row in enumerate(state['candidates']):
        url = row['url']
        text = state['documents'].get(i,state['documents'].get(str(i),''))
        digest = hashlib.sha256(text.encode()).hexdigest() if text else None
        record = reviewed.get(url,{})
        try:
            date = stamp(row.get('date'))
            if date >= LIMIT:
                reason = 'late'
            elif not record.get('archive'):
                reason = 'unverified vintage'
            elif not (date == stamp(record['published']) <= stamp(record['updated']) <= stamp(record['captured']) < LIMIT):
                reason = 'conflicting or late revision'
            elif not text.strip() or digest != record['sha256']:
                reason = 'missing or changed text'
            else:
                accepted[str(i)] = text
                reason = 'accepted'
        except (KeyError,ValueError,OverflowError):
            reason = 'unknown timestamp or provenance'
        audit.append(dict(id=i,url=url,date=row.get('date'),sha256=digest,record=record,reason=reason))
    return accepted,audit
