"""Five original casual PartyGrid V7 games. Server-authoritative, no dependencies."""
from math import hypot, isfinite
from random import Random
from secrets import randbits

W,H=960,540
MODES={
 'prop':('Prop Hunt',150,2,8,'Hide among colorful toy-room props; the scanner finds hidden friends.','moveAction',False),
 'freeze':('Freeze Tag',125,2,8,'Tag to freeze your friends, rescue teammates and dash around the rink.','moveAction',False),
 'delivery':('Delivery Dash',75,2,8,'Pick up color-coded packages, race to the matching shop and chain deliveries.','moveAction',True),
 'musical':('Musical Tiles',75,2,8,'Follow the visual party beat and claim a safe dance tile when it stops.','move',True),
 'memory':('Memory Duel',110,2,8,'Take turns flipping cards; match the cute symbols and collect pairs.','tap',True),
}

CONTROLLER_KEYS=('peek_card','peek_available','theme','reveals','tempo')

def _ps(r):return list(r['players'].values())
def _end(r,msg):r.update(phase='results',message=msg,until=0)
def _clamp(v,a,b):return max(a,min(b,v))
def _dist(a,b):return hypot(a['x']-b['x'],a['y']-b['y'])
def _move(p):
    x,y=p.get('dx',0),p.get('dy',0);n=max(1,hypot(x,y));return x/n,y/n
def _rng(d):
    n=d.get('seq',0);d['seq']=n+1;return Random(d['seed']+n*3119)
def _fx(d,x,y,c,kind='spark',life=.65,label=''):
    d.setdefault('bursts',[]).append(dict(x=x,y=y,color=c,kind=kind,life=life,maxlife=life,label=label))
def _decay(d,dt):
    for e in d.get('bursts',[]):e['life']-=dt
    d['bursts']=[e for e in d.get('bursts',[]) if e['life']>0]
def _walk(p,dt,speed=205,walls=None):
    dx,dy=_move(p);p['v7_move']=hypot(dx,dy)>.1
    if p['v7_move']:p['v7_fx']=dx;p['v7_fy']=dy
    for i in range(max(1,int(speed*dt/8)+1)):
        n=max(1,int(speed*dt/8)+1);x=_clamp(p['x']+dx*dt*speed/n,19,W-19);y=_clamp(p['y']+dy*dt*speed/n,65,H-22)
        def blocked(x,y):
            return any(hypot(x-_clamp(x,b['x'],b['x']+b['w']),y-_clamp(y,b['y'],b['y']+b['h']))<16 for b in (walls or []))
        if not blocked(x,p['y']):p['x']=x
        if not blocked(p['x'],y):p['y']=y
def _order_ids(r,d):
    valid=set(r['players']);return [i for i in d['order'] if i in valid]+[i for i in valid if i not in d['order']]
def _player_defaults(p):
    p.update(v7_cd=0.,v7_dash=0.,v7_pop=0.,v7_move=False,v7_fx=0.,v7_fy=1.,alive=True,finished=False)
def start(r):
    d=r['data'];ps=_ps(r);mode=r['mode']
    d.update(seed=randbits(32),seq=0,bursts=[])
    for p in ps:_player_defaults(p)
    if mode=='prop':
        ids=[p['id'] for p in ps];_rng(d).shuffle(ids)
        d.update(order=ids,round=0,target=len(ps),stage=0,timer=0.,hiders={},props=[],searched=[],found=[])
        _next_prop(r)
    elif mode=='freeze':
        ids=[p['id'] for p in ps];_rng(d).shuffle(ids)
        d.update(order=ids,round=0,target=len(ps),timer=0.,tagger='',freeze_round=0)
        _next_freeze(r)
    elif mode=='delivery':
        d.update(depots=[dict(x=127,y=134,key=0),dict(x=127,y=430,key=1),dict(x=830,y=134,key=2),dict(x=830,y=430,key=3)],
                 destinations=[dict(x=830,y=430,key=0),dict(x=830,y=134,key=1),dict(x=127,y=430,key=2),dict(x=127,y=134,key=3)],
                 walls=[dict(x=337,y=106,w=28,h=158),dict(x=337,y=350,w=28,h=100),dict(x=595,y=90,w=28,h=105),dict(x=595,y=280,w=28,h=190)],delivered=0,elapsed=0.)
        for i,p in enumerate(ps):
            p.update(x=420+(i%2)*115,y=110+(i//2)*115,delivery_target=(i+d['seed'])%4,delivery_has=False,delivery_combo=0,delivery_count=0,parcel_kind='standard',parcel_timer=0.,parcel_fragile=True)
    elif mode=='musical':
        tiles=[dict(id=y*5+x,x=100+x*192,y=129+y*152) for y in range(3) for x in range(5)]
        d.update(tiles=tiles,safe=[],claimed={},round=1,target=8,stage=0,timer=3.2,beat=0.,tempo=112)
        for i,p in enumerate(ps):p.update(x=120+(i%4)*240,y=175+(i//4)*200,v7_streak=0,v7_claimed=False)
    elif mode=='memory':
        ids=[p['id'] for p in ps];cards=list(range(8))*2;_rng(d).shuffle(cards);_rng(d).shuffle(ids)
        d.update(cards=cards,open=[],matched={},order=ids,turn=ids[0],timer=9.,resolve=0.,notice='Flip two cards.',pairs=0,last_match=False,peek={},peek_used=[])
        for p in ps:p.update(x=0,y=0)

def _next_prop(r):
    d=r['data'];ps=_ps(r);d['round']+=1
    if d['round']>d['target']:_end(r,'Toy-room rounds complete!');return
    ids=_order_ids(r,d)
    if not ids:_end(r,'Round complete');return
    hunter=ids[(d['round']-1)%len(ids)];rng=_rng(d)
    props=[dict(id=y*6+x,x=80+x*160,y=122+y*115,kind=rng.randrange(6)) for y in range(4) for x in range(6)]
    available=list(range(24));rng.shuffle(available)
    d.update(stage=0,timer=4.5,holder=hunter,hiders={},props=props,searched=[],found=[],bursts=[],decoys=[],reveals=[],theme=['toy room','garden','candy shop'][(d['round']-1)%3])
    for p in ps:
        _player_defaults(p);p['prop_swaps']=3
        if p['id']==hunter:p.update(x=480,y=270,role='Scanner')
        else:
            # The actual disguise slot is server-only, never encoded in the public player position.
            p.update(x=0,y=0,role='Prop');d['hiders'][p['id']]=available.pop()

def _finish_prop(r):
    d=r['data']
    for p in _ps(r):
        if p['id'] in d['hiders']:p['score']+=3
    # Only once scanning ends may surviving disguise slots become public.
    d.update(reveals=list(d['hiders'].values()),stage=2,timer=2.0,decoys=[])

def _prop_shift(r,p,random_step=False):
    d=r['data'];loc=d['hiders'].get(p['id'])
    if loc is None or p['v7_cd']>0 or d['stage']==2 or (d['stage']==1 and p['prop_swaps']<=0):return
    dx,dy=_move(p);x,y=loc%6,loc//6
    opts=[]
    if dx or dy:
        if abs(dx)>=abs(dy):opts=[(x+(1 if dx>0 else -1),y)]
        else:opts=[(x,y+(1 if dy>0 else -1))]
    if random_step or not opts:opts=[(x+1,y),(x-1,y),(x,y+1),(x,y-1)];_rng(d).shuffle(opts)
    for a,b in opts:
        i=b*6+a
        if 0<=a<6 and 0<=b<4 and i not in d['hiders'].values():
            d['hiders'][p['id']]=i;p['v7_cd']=.3 if d['stage']==0 else 4.
            if d['stage']==1:
                p['prop_swaps']-=1
                if loc not in d['decoys']:d['decoys'].append(loc)
                d['decoys']=[q for q in d['decoys'] if q not in d['hiders'].values()][-8:]
            return

def _next_freeze(r):
    d=r['data'];ps=_ps(r);d['round']+=1
    if d['round']>d['target']:_end(r,'Freeze-rink rounds complete!');return
    ids=_order_ids(r,d)
    if not ids:_end(r,'Round complete');return
    tag=ids[(d['round']-1)%len(ids)]
    d.update(tagger=tag,holder=tag,timer=min(22.,112./max(2,len(ps))),bursts=[],freeze_round=0)
    for i,p in enumerate(ps):
        _player_defaults(p);p.update(role='Tagger' if p['id']==tag else 'Skater',frozen=False,freeze_grace=1.,dash_timer=0.,ice_vx=0.,ice_vy=0.,rescue=0.)
        if p['id']==tag:p.update(x=480,y=270)
        else:p.update(x=(94,870,94,870,300,660,480,300)[i],y=(110,430,430,110,100,440,100,450)[i])

def _finish_freeze(r):
    d=r['data']
    for p in _ps(r):
        if p['id']!=d['tagger'] and not p['frozen']:p['score']+=3
    _next_freeze(r)

def _next_memory(r):
    d=r['data'];ids=_order_ids(r,d);old=d['turn']
    if not ids:_end(r,'All pairs complete!');return
    d['turn']=ids[(ids.index(old)+1)%len(ids)] if old in ids else ids[0];d['timer']=9.;d['notice']='Flip two cards.';d['peek']={}

def tick(r,dt,t):
    if r['phase']!='playing':return
    d=r['data'];ps=_ps(r);mode=r['mode'];_decay(d,dt)
    for p in ps:
        p['v7_cd']=max(0,p.get('v7_cd',0)-dt);p['v7_dash']=max(0,p.get('v7_dash',0)-dt);p['v7_pop']=max(0,p.get('v7_pop',0)-dt)
    if mode=='prop':
        d['timer']-=dt
        for b in d['searched']:b['ttl']-=dt
        d['searched']=[b for b in d['searched'] if b['ttl']>0]
        # Departed hiders do not block the next round.
        d['hiders']={k:v for k,v in d['hiders'].items() if k in r['players']}
        hunter=r['players'].get(d['holder'])
        if d['stage']==2:
            if d['timer']<=0:_next_prop(r)
            return
        if hunter is None:_finish_prop(r);return
        if d['stage']==0:
            if d['timer']<=0:d.update(stage=1,timer=min(26.,105./max(2,len(ps))))
        else:
            _walk(hunter,dt,260)
            if d['timer']<=0 or not d['hiders']:_finish_prop(r);return
        for p in ps:
            if p['id'] in d['hiders'] and hypot(*_move(p))>.35:_prop_shift(r,p)
    elif mode=='freeze':
        d['timer']-=dt;tag=r['players'].get(d['tagger'])
        if tag is None:_finish_freeze(r);return
        for p in ps:
            p['freeze_grace']=max(0,p.get('freeze_grace',0)-dt);p['dash_timer']=max(0,p.get('dash_timer',0)-dt)
            if p['frozen']:p.update(v7_move=False,ice_vx=0.,ice_vy=0.);continue
            dx,dy=_move(p);speed=(220 if p is tag else 205)+(100 if p['v7_dash']>0 else 0)
            blend=min(1,dt*7.0);p['ice_vx']+=(dx*speed-p['ice_vx'])*blend;p['ice_vy']+=(dy*speed-p['ice_vy'])*blend
            p['x']=_clamp(p['x']+p['ice_vx']*dt,19,W-19);p['y']=_clamp(p['y']+p['ice_vy']*dt,65,H-22)
            p['v7_move']=hypot(p['ice_vx'],p['ice_vy'])>10
            if hypot(dx,dy)>.1:p['v7_fx'],p['v7_fy']=dx,dy
        if tag['v7_cd']<=0:
            hit=[p for p in ps if p is not tag and not p['frozen'] and p['freeze_grace']<=0 and _dist(p,tag)<33]
            if hit:
                p=min(hit,key=lambda p:(_dist(p,tag),p['id']));p['frozen']=True;p['v7_pop']=.5;p['rescue']=0.
                tag['score']+=3;tag['v7_cd']=.32;d['freeze_round']+=1;_fx(d,p['x'],p['y'],'#91e6ff','freeze',.6,'ICE!')
        for frozen in [p for p in ps if p['frozen']]:
            candidates=[p for p in ps if p is not tag and not p['frozen'] and _dist(p,frozen)<53]
            if candidates and _dist(frozen,tag)>42:
                p=min(candidates,key=lambda p:(_dist(p,frozen),p['id']))
                frozen['rescue']=1. if _dist(p,frozen)<36 else min(1.,frozen['rescue']+dt*1.6)
                if frozen['rescue']>=1.:
                    frozen['frozen']=False;frozen['freeze_grace']=1.75;frozen['rescue']=0.
                    p['score']+=1;frozen['v7_pop']=.4;_fx(d,frozen['x'],frozen['y'],'#ffdb82','spark',.6,'FREE!')
            else:frozen['rescue']=max(0.,frozen['rescue']-dt)
        if d['timer']<=0 or all(p is tag or p['frozen'] for p in ps):_finish_freeze(r)
    elif mode=='delivery':
        d['elapsed']+=dt
        for p in ps:
            _walk(p,dt,325 if p['v7_dash']>0 else 195,d['walls'])
            target=p['delivery_target'];depot=d['depots'][target];shop=d['destinations'][target]
            if p['delivery_has']:p['parcel_timer']=max(0,p['parcel_timer']-dt)
            if not p['delivery_has'] and _dist(p,depot)<36:
                p['delivery_has']=True;p['parcel_timer']=12. if p['parcel_kind']=='urgent' else 0.;p['parcel_fragile']=True;_fx(d,depot['x'],depot['y'],p['color'],'spark',.5,'PICKED UP')
            elif p['delivery_has'] and _dist(p,shop)<38:
                p['delivery_count']+=1;p['delivery_combo']+=1;value=3 if p['delivery_count']%3==0 else 1
                value+=int(p['parcel_kind']=='urgent' and p['parcel_timer']>0 or p['parcel_kind']=='fragile' and p['parcel_fragile'])
                p['parcel_kind']=['urgent','fragile','standard'][(p['delivery_count']-1)%3];p['parcel_timer']=0.
                p['score']+=value;p['delivery_has']=False;p['v7_pop']=.4;d['delivered']+=1
                p['delivery_target']=(target+1+_rng(d).randrange(3))%4
                _fx(d,shop['x'],shop['y'],p['color'],'spark',.72,'+'+str(value)+' DELIVERED')
    elif mode=='musical':
        d['timer']-=dt;d['beat']+=dt*d['tempo']/60.
        if d['stage']!=2:
            for p in ps:_walk(p,dt,235)
        if d['stage']==0 and d['timer']<=0:
            n=max(1,len(ps)-1-(d['round']-1)//2);d['safe']=_rng(d).sample(range(15),n);d.update(stage=1,timer=3.9,claimed={})
            for p in ps:p['v7_claimed']=False
        elif d['stage']==1 and d['timer']<=0:
            claimed={}
            for key in d['safe']:
                tile=d['tiles'][key]
                options=[p for p in ps if p['id'] not in claimed.values() and abs(p['x']-tile['x'])<58 and abs(p['y']-tile['y'])<55]
                if options:
                    p=min(options,key=lambda p:(_dist(p,tile),p['id']));claimed[str(key)]=p['id'];p['v7_claimed']=True
                    p['v7_streak']+=1;p['score']+=2+(p['v7_streak']%3==0);_fx(d,tile['x'],tile['y'],p['color'],'spark',.65,'SAFE!')
            for p in ps:
                if not p['v7_claimed']:p['v7_streak']=0
            d.update(claimed=claimed,stage=2,timer=1.)
        elif d['stage']==2 and d['timer']<=0:
            if d['round']>=d['target']:_end(r,'Dance party complete!');return
            d.update(round=d['round']+1,stage=0,timer=3.2,safe=[],claimed={},tempo=min(144,d['tempo']+4))
    elif mode=='memory':
        if d['turn'] not in r['players']:_next_memory(r)
        for k,v in list(d['peek'].items()):
            v['ttl']-=dt
            if v['ttl']<=0:d['peek'].pop(k,None)
        if d['resolve']>0:
            d['resolve']-=dt
            if d['resolve']<=0:
                if d['last_match']:
                    d['open']=[];d['timer']=9.;d['notice']='Match! Go again.'
                    if len(d['matched'])>=16:_end(r,'All eight pairs found!')
                else:d['open']=[];_next_memory(r)
        else:
            d['timer']-=dt
            if d['timer']<=0:d['open']=[];_next_memory(r)

def _card_index(a):
    try:x,y=float(a.get('x',-1)),float(a.get('y',-1))
    except (ValueError,TypeError):return None
    if not isfinite(x) or not isfinite(y):return None
    u,v=x-248,y-69
    if not(0<=u<4*116 and 0<=v<4*113):return None
    if u%116>104 or v%113>101:return None
    return int(v//113)*4+int(u//116)
def action(r,p,a,t):
    if r['phase']!='playing' or not p.get('alive',True):return
    d=r['data'];mode=r['mode']
    if mode=='prop':
        if p['id']==d['holder'] and d['stage']==1 and p['v7_cd']<=0:
            props=[q for q in d['props'] if _dist(q,p)<65]
            if not props:return
            slot=min(props,key=lambda q:_dist(q,p));i=slot['id'];p['v7_cd']=1.1
            hidden=next((k for k,v in d['hiders'].items() if v==i),None)
            if hidden:
                other=r['players'].get(hidden);d['hiders'].pop(hidden,None);d['found'].append(i);p['score']+=4
                if other:other['finished']=True
                _fx(d,slot['x'],slot['y'],'#ffd888','spark',.65,'FOUND!')
            else:
                d['searched'].append(dict(id=i,ttl=3.))
                decoy=i in d['decoys']
                if decoy:d['decoys'].remove(i)
                _fx(d,slot['x'],slot['y'],'#9acde7','spark',.45,'DECOY!' if decoy else 'EMPTY')
        elif p['id'] in d['hiders']:_prop_shift(r,p,True)
    elif mode=='freeze' and not p['frozen'] and p['v7_dash']<=0:
        # Sprint has its own cooldown, separate from the tagger's short contact lock.
        if p.get('dash_timer',0)<=0:p['v7_dash']=.42;p['dash_timer']=3.2
    elif mode=='delivery' and p['v7_cd']<=0:
        p['v7_cd']=2.4;p['v7_dash']=.45
        if p['delivery_has'] and p['parcel_kind']=='fragile':p['parcel_fragile']=False
        _fx(d,p['x'],p['y'],p['color'],'spark',.35,'ZIP!')
    elif mode=='memory' and p['id']==d['turn'] and d['resolve']<=0:
        idx=_card_index(a)
        # One private peek per match, only on your turn before flipping.
        try:badge_tap=float(a.get('x',-1))>=0 and float(a.get('x',-1))<220 and 0<=float(a.get('y',-1))<55
        except (ValueError,TypeError):badge_tap=False
        if a.get('kind')=='peek' or badge_tap:
            if d['open'] or p['id'] in d['peek_used']:return
            options=[i for i in range(16) if str(i) not in d['matched']]
            if options:
                chosen=idx if idx in options else _rng(d).choice(options)
                d['peek_used'].append(p['id']);d['peek'][p['id']]={'cell':chosen,'ttl':1.25}
            return
        d['peek'].pop(p['id'],None)
        if idx is None or idx in d['open'] or str(idx) in d['matched']:return
        d['open'].append(idx)
        if len(d['open'])==1:d['notice']='Find the matching card.'
        if len(d['open'])==2:
            i,j=d['open'];same=d['cards'][i]==d['cards'][j];d['last_match']=same;d['resolve']=.9
            if same:
                d['matched'][str(i)]=p['id'];d['matched'][str(j)]=p['id'];p['score']+=2;d['pairs']+=1;d['notice']='Pair matched!'
                _fx(d,480,288,p['color'],'spark',.75,'PAIR!')
            else:d['notice']='Try another pair next turn.'

def timeout(r):
    if r['mode']=='prop' and r['data']['stage']!=2:
        r['data']['reveals']=list(r['data']['hiders'].values())
        for p in _ps(r):
            if p['id'] in r['data']['hiders']:p['score']+=3
    if r['mode']=='freeze':
        for p in _ps(r):
            if p['id']!=r['data']['tagger'] and not p.get('frozen'):p['score']+=3
    _end(r,'Time! Check the final standings.')

def public(r,p,d):
    """Filter the game-specific copy before serializing any state."""
    d.pop('seed',None);d.pop('seq',None)
    if r['mode']=='prop':
        hidden=d.pop('hiders',{});loc=hidden.get(p['id'])
        d.pop('decoys',None)
        if d['stage']!=2 and r['phase']!='results':d.pop('reveals',None)
        else:loc=None
        d['remaining']=len(hidden)
        if loc is not None:
            d['own_prop']=loc;d['role']='Prop'
            d['notice']='Your prop: '+chr(65+loc%6)+str(loc//6+1)+'. '+str(p.get('prop_swaps',0))+' scan-phase swaps left.'
        elif p['id']==d['holder']:
            d['role']='Scanner';d['notice']='Wait for the hide countdown.' if d['stage']==0 else 'Hiding spots revealed!' if d['stage']==2 else 'Walk near a prop and tap SCAN.'
        elif p.get('display') or p.get('spectator'):d['notice']='Props are choosing a spot.' if d['stage']==0 else 'Find the disguised friends!'
        else:d['notice']='Found! Watch the rest of this round.'
    elif r['mode']=='memory':
        shown=set(d['open'])|{int(k) for k in d['matched']}
        peek=d.pop('peek',{}).get(p['id']);used=d.pop('peek_used',[])
        d['peek_available']=p['id'] not in used and p['id']==d['turn'] and not d['open'] and d['resolve']<=0
        if peek:
            d['peek_card']={'cell':peek['cell'],'value':d['cards'][peek['cell']],'ttl':peek['ttl']}
            shown.add(peek['cell'])
        d['cards']=[v if i in shown else -1 for i,v in enumerate(d['cards'])]
    return d

# Optional server bot hook. Never reads concealed card faces or disguise locations
# when acting as an opposing player.
def bot_step(r,p,t):
    d=r['data'];mode=r['mode']
    def aim(x,y):
        dx,dy=x-p['x'],y-p['y'];n=max(1,hypot(dx,dy));p['dx']=dx/n;p['dy']=dy/n
    if p.get('finished'):return
    p['last_input']=t
    rng=Random(d.get('seed',0)+sum(ord(c) for c in p['id'])+int(t*2))
    if mode=='prop':
        if p['id']!=d['holder']:
            p['dx']=p['dy']=0
            if rng.random()<.18:action(r,p,{},t)
        elif d['stage']==1:
            searched={x['id'] for x in d['searched']}|set(d['found'])
            opts=[q for q in d['props'] if q['id'] not in searched] or d['props']
            q=min(opts,key=lambda q:(_dist(q,p),q['id']));aim(q['x'],q['y'])
            if _dist(q,p)<55:action(r,p,{},t)
    elif mode=='freeze':
        tag=r['players'].get(d['tagger'])
        if tag is None:return
        if p is tag:
            opts=[q for q in _ps(r) if q is not p and not q['frozen']]
            if opts:
                q=min(opts,key=lambda q:_dist(q,p));aim(q['x'],q['y'])
        elif not p['frozen']:
            frozen=[q for q in _ps(r) if q['frozen'] and _dist(tag,q)>110]
            if frozen:
                q=min(frozen,key=lambda q:_dist(q,p));aim(q['x'],q['y'])
            else:
                dx,dy=p['x']-tag['x'],p['y']-tag['y'];x=_clamp(p['x']+dx,40,920);y=_clamp(p['y']+dy,90,490)
                if abs(x-p['x'])+abs(y-p['y'])<10:x,y=480,270
                aim(x,y)
        if rng.random()<.14:action(r,p,{},t)
    elif mode=='delivery':
        q=(d['destinations'] if p['delivery_has'] else d['depots'])[p['delivery_target']]
        # Use the same two broad corridors visible on the toy town board.
        direction=1 if q['x']>p['x'] else -1
        walls=[(337,365,303),(595,623,237)]
        if direction<0:walls.reverse()
        goal=(q['x'],q['y'])
        for left,right,gap in walls:
            before=left-21 if direction>0 else right+21
            after=right+21 if direction>0 else left-21
            crossing=(p['x']<after and q['x']>after) if direction>0 else (p['x']>after and q['x']<after)
            if crossing:
                goal=(before,gap) if abs(p['y']-gap)>16 and abs(p['x']-before)>4 and ((p['x']<before) if direction>0 else (p['x']>before)) else (after,gap)
                break
        aim(*goal)
        if rng.random()<.15:action(r,p,{},t)
    elif mode=='musical':
        if d['stage']==1:
            q=min((d['tiles'][i] for i in d['safe']),key=lambda q:_dist(q,p));aim(q['x'],q['y'])
        elif d['stage']==0:aim(480+100*cos_approx(t+p['x']),270+100*cos_approx(t+p['y']))
    elif mode=='memory' and d['turn']==p['id'] and d['resolve']<=0:
        if t<p.get('v7_bot_wait',0):return
        p['v7_bot_wait']=t+.58
        options=[i for i in range(16) if i not in d['open'] and str(i) not in d['matched']]
        # Random unknown card choice; the bot cannot peek at hidden symbols.
        if options:
            i=rng.choice(options);action(r,p,{'x':248+(i%4)*116+52,'y':69+(i//4)*113+50},t)
def cos_approx(t):
    # Cheap periodic joystick drift for a bot during visual dance phase.
    t=t%4
    return 1-abs(t-2)
