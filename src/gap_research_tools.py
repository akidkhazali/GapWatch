"""Discovery only. Never pass raw results to the historical committee."""
from threading import Lock

class Session:
    def __init__(self, transport):
        self.transport = transport
        self.lock = Lock()
        self.remaining = 6
        self.links = set()

    def _call(self, endpoint, payload):
        with self.lock:
            if not self.remaining:
                raise RuntimeError('Research budget exhausted')
            self.remaining -= 1
        return self.transport(endpoint, payload)

    def search(self, query):
        if not query.strip() or len(query)>300:
            raise ValueError('Invalid query')
        rows = self._call('search', dict(query=query, limit=5, search_provider='exa'))['results']
        self.links.update(x['url'] for x in rows if x['url'].startswith('https://'))
        return rows

    def document(self, url):
        if url not in self.links:
            raise ValueError('Unknown link')
        data = self._call('scrape', {'url':url})
        if not data['content'].strip():
            raise ValueError('Empty document')
        return data


def venice(endpoint, payload):
    import json, os, urllib.request as http
    if endpoint not in ('search','scrape'):
        raise ValueError('Invalid endpoint')
    req = http.Request('https://api.venice.ai/api/v1/augment/'+endpoint,
                       json.dumps(payload).encode(), {'Content-Type':'application/json'})
    req.add_unredirected_header('Authorization','Bearer '+os.environ['VENICE_API_KEY'])
    with http.urlopen(req,timeout=25) as response:
        return json.loads(response.read(4000000))
