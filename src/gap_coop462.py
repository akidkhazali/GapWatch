"""Isolated WMT experiment; no production routing."""
import json,os,sys
import gap_swarm462 as s
import gap_senior461q as q

OUT=s.ROOT/'462-cooperation'
def load(path): return json.loads(path.read_text(encoding='utf8'))
def control(): return load(s.ROOT/'461q3a/WMT.json')

def prepare():
    a=control()
    body=a['request']
    packet=json.loads(body['messages'][1]['content'])
    w=s.core(s.TIME)
    jobs=s.requests(w)
    if jobs!=load(s.OUT/'jobs.json') or packet!=dict(cutoff=s.TIME,evidence=s.packet_ids(w)) or body['model']!=s.MODEL:
        raise ValueError('Control mismatch')
    drafts={}
    for role,job in jobs.items():
        raw=load(s.OUT/(role+'.json'))
        choice,=raw['choices']
        if raw['model']!=s.MODEL or choice['finish_reason']!='stop' or job['messages'][1]!=body['messages'][1]:
            raise ValueError('Mismatch')
        n=json.loads(choice['message']['content'])
        s.validate(n,packet['evidence'])
        drafts[role]=n
    packet['unverified_drafts']=drafts
    body['messages'][1]['content']=json.dumps(packet)
    return body

def evaluate(reply):
    return q.review(lambda _:reply,s.packet_ids(s.core(s.TIME)),s.TIME,transactions=True)

def main(live):
    body=prepare()
    if live:
        key=s.credential(os.environ)
        OUT.mkdir()
        (OUT/'protocol.txt').write_text('WMT development only. Same six criteria. Reject regression, unsupported claims, lost useful tests or no material gain. Default stays solo. One request.')
        (OUT/'request.json').write_text(json.dumps(body))
        try: raw=s.post(body,key)
        except s.ProviderError as exc:
            (OUT/'status.txt').write_text(str(exc.args[0]))
            raise
        (OUT/'raw.json').write_text(json.dumps(raw))
    if body!=load(OUT/'request.json'): raise ValueError('Request drift')
    a=evaluate(load(OUT/'raw.json'))
    a['request']=body
    a['dispatches']=int(live)
    if live: (OUT/'result.json').write_text(json.dumps(a))
    if a.get('brief')!=load(OUT/'result.json').get('brief'): raise ValueError('Replay')
    print(a.get('reason'),a.get('usage',{}).get('total_tokens'),a.get('brief',{}))

if __name__=='__main__': main(sys.argv[1:]==['--live'])
