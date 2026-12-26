"""Room-level features, isolated from game physics."""
import math,random,time,secrets
BOT_MODES={'tag','color','kitchen','gravity','party','race','turbo','soccer','clash','gems','trails','golf','hockey','freeze','delivery','musical','volley','prop','memory','stack','bump','cards','bingo','ludo'}
def init(r):
    r.setdefault('game_config',{})
    r.setdefault('chat',[])
    r.setdefault('votes',{})
    r.setdefault('password','')
    r.setdefault('ready_required',False)
    r.setdefault('team_shuffle',False)
    r.setdefault('bot_level','normal')
    r.setdefault('locked',False)
    r.setdefault('muted',[])
    r.setdefault('cheers',[])
    r.setdefault('afk_skip',False)
    r.setdefault('content_packs',{})
def settings(r,a):
    init(r)
    mode=a.get('game')
    if isinstance(mode,str) and len(mode)<30:
        allowed={'map','powerups','laps','goalLimit','duration','difficulty','pack','rounds','pattern','quick','turnTime','hints'}
        raw=a.get('settings',{});raw=raw if isinstance(raw,dict) else {};conf={k:v for k,v in raw.items() if k in allowed and isinstance(v,(str,int,bool)) }
        if 'difficulty' in conf and conf['difficulty'] not in ('easy','normal','hard'):conf.pop('difficulty',None)
        if 'rounds' in conf and (type(conf['rounds']) is not int or not 1<=conf['rounds']<=5):conf.pop('rounds',None)
        if 'turnTime' in conf and (type(conf['turnTime']) is not int or not 8<=conf['turnTime']<=30):conf.pop('turnTime',None)
        if 'pattern' in conf and conf['pattern'] not in ('lines','one-line','two-lines','corners','full-house'):conf.pop('pattern',None)
        if 'quick' in conf and type(conf['quick']) is not bool:conf.pop('quick',None)
        if 'hints' in conf and type(conf['hints']) is not bool:conf.pop('hints',None)
        if conf.get('pack') not in ('general','tech','desi','anime','custom'):conf.pop('pack',None)
        if conf.get('pack')=='custom' and mode not in r['content_packs']:raise ValueError('Upload a custom pack first')
        r['game_config'].setdefault(mode,{}).update(conf)
    if 'ready_required' in a:r['ready_required']=bool(a['ready_required'])
    if 'team_shuffle' in a:r['team_shuffle']=bool(a['team_shuffle'])
    if 'afk_skip' in a:r['afk_skip']=bool(a['afk_skip'])
    if a.get('bot_level') in ('easy','normal','hard'):r['bot_level']=a['bot_level']
def add_chat(r,p,a,t):
    init(r)
    if p['id'] in r['muted']:raise ValueError('Host muted your chat')
    if t-p.get('last_chat',-100)<.75:return
    p['last_chat']=t
    msg=str(a.get('text','')).strip()[:150]
    if msg:r['chat']=(r['chat']+[{'id':secrets.token_hex(4),'name':p['name'],'text':msg}])[-20:]
def bot_tick(r,p,t,action):
    if not p.get('alive',True) or p.get('finished'):return
    if t<p.get('bot_next',0):return
    p['bot_next']=t+random.uniform(.13,.24)*({'easy':1.8,'hard':.6}.get(r.get('bot_level'),1))
    p['last_input']=t
    d=r['data'];m=r['mode'];others=[q for q in r['players'].values() if q is not p and q.get('alive',True)]
    target={'x':random.uniform(60,900),'y':random.uniform(55,485)}
    def nearest(a):return min(a,key=lambda q:math.hypot(q['x']-p['x'],q['y']-p['y'])) if a else target
    if m=='tag':
        if d.get('holder')==p['id']:target=nearest(others)
        else:
            h=next((q for q in others if q['id']==d.get('holder')),None)
            if h:target={'x':p['x']+(p['x']-h['x']),'y':p['y']-110}
        if random.random()<.38:action(r,p,{'kind':'jump'})
        if random.random()<.12:action(r,p,{'kind':'dash'})
    elif m=='party':
        if d.get('stage')==0:
            target={'x':950,'y':p['y']-100}
            if random.random()<.55:action(r,p,{'kind':'jump'})
        elif d.get('stage')==2:
            if t>d.get('show_until',t):action(r,p,{'button':random.randrange(4)})
            return
    elif m=='kitchen':
        target={'x':480,'y':270} if p.get('carry') else next((f for f in d.get('items',[]) if f['kind']==d['recipe'][d['progress']]),target)
        if p.get('carry') and p['carry']!=d['recipe'][d['progress']]:action(r,p,{})
    elif m=='gravity':
        target={'x':950,'y':p['y']}
        if random.random()<.15:action(r,p,{})
    elif m=='golf':
        h=d.get('hole',target);action(r,p,{'x':h['x']+random.randint(-40,40),'y':h['y']+random.randint(-40,40)});return
    elif m=='soccer':target=d.get('ball',target)
    elif m=='hockey':target=d.get('puck',target)
    elif m=='gems':target=nearest(d.get('gems',[]))
    elif m=='race':
        gates=d.get('gates',[]);target=gates[int(p.get('gate',0))%len(gates)] if gates else target
    elif m=='volley':target=d.get('ball',target)
    elif m=='delivery':target=nearest(d.get('parcels',[]) or d.get('destinations',[]))
    elif m in ('freeze','clash','turbo'):target=nearest(others)
    else:
        if t<p.get('bot_target_until',0):target=p.get('bot_target',target)
        else:p['bot_target']=target;p['bot_target_until']=t+random.uniform(.6,1.6)
    dx,dy=target['x']-p['x'],target['y']-p['y'];n=max(1,math.hypot(dx,dy));p['dx']=dx/n;p['dy']=dy/n
    if m not in ('tag','party','gravity','kitchen','golf') and random.random()<.15:action(r,p,{'kind':'action'})

def cheer(r,p,a,t):
    init(r)
    if p['id'] in r['muted']:raise ValueError('Host muted your reactions')
    if t-p.get('last_cheer',-100)<1.5:return
    value=a.get('reaction')
    if value not in ('👏','🎉','😂','🔥','GG!','💚'):raise ValueError('Choose a reaction')
    p['last_cheer']=t
    r['cheers']=(r['cheers']+[{'id':secrets.token_hex(4),'name':p['name'],'reaction':value}])[-6:]
