"""Build a news-only morning feature row from locally saved SEC exhibit extracts."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import urlsplit

from gap_guidance import compare, extract_gm_eps, extract_walmart_eps


def morning_features(cik, start, cutoff, documents):
    if start.utcoffset() is None or cutoff.utcoffset() is None or start >= cutoff:
        raise ValueError('Expected increasing timezone-aware window bounds')
    events = {}
    for stamp, url, path in documents:
        accepted = datetime.fromisoformat(stamp)
        if accepted.utcoffset() is None:
            raise ValueError('Exhibit acceptance time must include a timezone')
        source = urlsplit(url)
        parts = source.path.strip('/').split('/')
        if (source.scheme != 'https' or source.netloc not in ('www.sec.gov', 'sec.gov')
                or len(parts) != 6 or parts[:3] != ['Archives', 'edgar', 'data']
                or parts[3].lstrip('0') != cik.lstrip('0')):
            raise ValueError(f'Expected an SEC archive exhibit for CIK {cik}: {url}')
        if accepted >= cutoff:
            continue
        if url in events:
            raise ValueError(f'Duplicate exhibit: {url}')
        text = Path(path).read_text(encoding='utf-8')
        feature = extract_gm_eps(text, stamp, url) or extract_walmart_eps(text, stamp, url)
        events[url] = (accepted, feature)
    overnight = sorted((at, url) for url, (at, _) in events.items() if at >= start)
    guidance = {'change': 'unknown'}
    if len(overnight) == 1:
        _, url = overnight[0]
        guidance = compare(events[url][1], [feature for other, (_, feature) in events.items() if other != url], cutoff)
    return dict(cik=cik, cutoff=cutoff.isoformat(), coverage='saved_exhibits_only',
                saved_exhibit_count=len(overnight),
                minutes_since_latest=(cutoff - overnight[-1][0]).total_seconds() / 60 if overnight else None,
                sources=[url for _, url in overnight], guidance=guidance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding='utf-8'))
    documents = [(d['accepted_at'], d['url'], args.manifest.parent / d['path']) for d in data['documents']]
    print(json.dumps(morning_features(data['cik'], datetime.fromisoformat(data['start']),
                                      datetime.fromisoformat(data['cutoff']), documents), indent=2))


if __name__ == '__main__':
    main()
