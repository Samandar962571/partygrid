"""Browser local authority. No sockets, server threads or external services."""
import json
import browser_core as g
from math import isfinite

_LAST=g.now()
PEER_FIELDS={'id','name','avatar','color','score','alive','finished','team','bot','ready'}

def out(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False)
def request(raw):
    try:
        a=json.loads(raw)
        if not isinstance(a,dict):raise ValueError('Invalid operation')
        return out({'ok':True,'value':g.api(a)})
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return out({'ok':False,'error':str(e) or 'Invalid request'})

def advance():
    global _LAST
    t=g.now();dt=min(.1,max(0,t-_LAST));_LAST=t
    for key,r in list(g.rooms.items()):
        for pid,p in list(r.get('spectators',{}).items()):
            if t-p['last']>180:del r['spectators'][pid]
        for pid,p in list(r['players'].items()):
            if not p.get('bot') and t-p['last']>180:del r['players'][pid]
        if r.get('display') and t-r['display']['last']>180:r.update(display=None,host='',phase='results',message='Shared screen disconnected.',until=0,scored=True)
        if not any(not p.get('bot') for p in r['players'].values()) and not r.get('display'):del g.rooms[key];continue
        if r.get('layout')!='shared' and r['host'] not in r['players']:r['host']=next((p['id'] for p in g.gameplayers(r) if not p.get('bot')),next(iter(r['players']),''))
        g.tick(r,dt,t);g.finalize(r)
    return 0

def states(raw):
    arr=json.loads(raw);result=[]
    for q in arr[:20]:
        r=g.rooms.get(str(q.get('code','')).upper());p=g.auth(r,str(q.get('token','')))
        if not p:result.append(None);continue
        p['last']=g.now();g.finalize(r)
        s=g.snapshot(r,p)
        if not q.get('initial'):s.pop('catalog',None)
        if s['phase']!='lobby':
            s.pop('chat',None);s.pop('votes',None);s.pop('game_config',None)
            if s.get('tournament'):s['tournament']={k:v for k,v in s['tournament'].items() if k!='history'}
        if s.get('controller') and s['phase']!='lobby':
            s['players']=[v if v['id']==s['you'] else {k:x for k,x in v.items() if k in PEER_FIELDS} for v in s['players']]
        result.append(s)
    return out(result)
