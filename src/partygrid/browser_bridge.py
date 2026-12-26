"""Browser local authority. No sockets, server threads or external services."""
import json
from . import engine as g

_LAST=g.now()

def out(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False)
def request(raw):
    try:
        a=json.loads(raw)
        if not isinstance(a,dict):raise ValueError('Invalid operation')
        return out({'ok':True,'value':g.api(a,source='browser-local')})
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return out({'ok':False,'error':str(e) or 'Invalid request'})

def advance():
    global _LAST
    t=g.now();dt=min(.1,max(0,t-_LAST));_LAST=t
    g.advance(dt,t)
    return 0

def states(raw):
    arr=json.loads(raw);result=[]
    for q in arr[:20]:
        s=g.transport_state(str(q.get('code','')).upper(),str(q.get('token','')),str(q.get('view','')),bool(q.get('initial')))
        result.append(s)
    return out(result)
