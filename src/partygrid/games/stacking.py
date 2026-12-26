"""Sky Stack — original toy-block tower race with deterministic arcade physics."""
from math import sin, isfinite
from random import Random
from secrets import randbits

MODES={'stack':('Sky Stack',105,2,8,'Rotate and drop colorful toy blocks. Balance the tallest tower before it wobbles off the clouds!','moveAction',True)}
W,H=960,540
LANE=120
UNIT=19.
FLOOR=493.
SHAPES={
    'puff':((0,0),),
    'bean':((0,0),(1,0)),
    'beam':((0,0),(1,0),(2,0)),
    'square':((0,0),(1,0),(0,1),(1,1)),
    'corner':((0,0),(0,1),(1,1)),
    'stairs':((0,0),(1,0),(1,1),(2,1)),
    'bridge':((0,0),(1,0),(2,0),(0,1),(2,1)),
    'flower':((1,0),(0,1),(1,1),(2,1)),
}
NAMES={'puff':'Puff','bean':'Bean','beam':'Beam','square':'Square','corner':'Corner','stairs':'Stairs','bridge':'Bridge','flower':'Flower'}
MAPS={
    'classic':dict(base=84.,speed=105.,wind=0.,tol=7.,target=342.,name='Cotton Clouds'),
    'breeze':dict(base=78.,speed=108.,wind=21.,tol=6.,target=323.,name='Breezy Balloons'),
    'frost':dict(base=88.,speed=92.,wind=0.,tol=3.,target=323.,name='Ice Cream Peaks'),
    'city':dict(base=86.,speed=118.,wind=7.,tol=6.,target=342.,name='Rooftop City'),
    'moon':dict(base=88.,speed=68.,wind=0.,tol=6.,target=342.,name='Moon Bounce'),
    'sunset':dict(base=92.,speed=142.,wind=8.,tol=6.,target=342.,name='Sunset Sky'),
}
COLORS=['#f6b6d6','#81d9f0','#f9d378','#b7b0ef','#a5dfa8','#f2a7a3','#93c7f8','#f4c4a2']
CELLS={}
for key,pts in SHAPES.items():
    w=max(x for x,y in pts)+1;h=max(y for x,y in pts)+1
    original=[((x-(w-1)/2)*UNIT,(y-(h-1)/2)*UNIT) for x,y in pts]
    for rot in range(4):
        offs=[]
        for x,y in original:
            for _ in range(rot):x,y=-y,x
            offs.append((x,y))
        CELLS[key,rot]=tuple(offs)

def _ps(r):return list(r['players'].values())
def _clamp(v,a,b):return max(a,min(v,b))
def _end(r,msg):r.update(phase='results',message=msg,until=0)
def offsets(piece):return CELLS[piece['shape'],piece['rot']%4]
def bounds(piece):
    c=offsets(piece);u=UNIT/2
    return (min(x for x,y in c)-u,max(x for x,y in c)+u,min(y for x,y in c)-u,max(y for x,y in c)+u)
def boxes(piece):
    u=UNIT/2
    return [(piece['x']+x-u,piece['x']+x+u,piece['y']+y-u,piece['y']+y+u) for x,y in offsets(piece)]
def com(piece):return piece['x']+sum(x for x,y in offsets(piece))/len(offsets(piece))
def _mass(piece):return len(offsets(piece))*(1.7 if piece.get('kind')=='heavy' else 1.)
def _ov(a,b):return min(a[1],b[1])-max(a[0],b[0])
def _piece_for(d,index):
    """Each lane uses the same seeded piece sequence for fair head-to-head play."""
    sequence=('bean','corner','square','beam','flower','stairs','bridge','puff')
    group,i=divmod(index,len(sequence))
    bag=list(sequence);Random(d['seed']+group*9973).shuffle(bag)
    # Every bag has the same eight unique pieces, but in a new shared order.
    return bag[i],COLORS[(index*3+group)%len(COLORS)]

def _spawn(d,lane,p):
    i=lane['serial'];shape,color=_piece_for(d,i);lane['serial']+=1
    piece={'id':i,'shape':shape,'color':color,'rot':0,'x':LANE/2,'y':80.}
    # Fair special blocks: every lane shares the same sequence. Only themed modes opt in.
    if d.get('specials') and i%7==4:piece['kind']='glue'
    elif d.get('specials') and i%7==6:piece['kind']='heavy'
    else:piece['kind']='normal'
    lane['active']=piece;lane['rotate_cd']=0.;lane['ghost_y']=None;lane['status']='FALLING';lane['next']=_piece_for(d,i+1)[0]
    p['stack_next']=NAMES[lane['next']];p['stack_status']='Stacking'
    p['stack_piece']=NAMES[shape]+(' · '+piece['kind'].upper() if piece['kind']!='normal' else '')
    dist=_landing_distance(lane,piece,d)
    lane['ghost_y']=piece['y']+dist if dist is not None else None
    # Spawn at the highest point of the safe airspace; don't materialize inside another block.
    if _overlaps(lane,piece,d):
        lane['active']=None;lane['ghost_y']=None;lane['status']='TOP';p['finished']=True;p['stack_status']='Sky high!'

def start(r):
    d=r['data'];ps=_ps(r);conf=r.get('game_config',{}).get('stack',{})
    key=conf.get('map','classic')
    if key=='random':key=Random(randbits(32)).choice(tuple(MAPS))
    if key not in MAPS:key='classic'
    spec=MAPS[key]
    d.update(map=key,map_name=spec['name'],base=spec['base'],speed=spec['speed'],wind_strength=spec['wind'] if conf.get('powerups',True) is not False else 0.,wind=0.,specials=key in ('city','moon') and conf.get('powerups',True) is not False,tol=spec['tol'],preview=conf.get('piecePreview',True) is not False,target=conf.get('targetHeight') if conf.get('targetHeight') in (260,323,342) else spec['target'],floor=FLOOR,unit=UNIT,lane_width=LANE,elapsed=0.,seed=randbits(32),lanes={})
    for i,p in enumerate(ps):
        lane=dict(stack=[],active=None,debris=[],unstable=None,serial=0,spawn_wait=0.,rotate_cd=0.,up=False,hold=0.,placed=0,misses=0,milestone=0,milestoneFlash=0.,status='FALLING',next='',flash=0.)
        d['lanes'][p['id']]=lane;p.update(x=(i+.5)*W/max(1,len(ps)),y=FLOOR,score=0,alive=True,finished=False,stack_height=0,stack_milestone=0,stack_status='Ready',stack_pieces=0,stack_misses=0,stack_next='',stack_piece='')
        p.pop('stack_bot_piece',None);p.pop('stack_bot_target',None)
        _spawn(d,lane,p)

def _overlaps(lane,piece,d):
    for a in boxes(piece):
        if _ov(a,(LANE/2-d['base']/2,LANE/2+d['base']/2,FLOOR,FLOOR+15))>.45 and min(a[3],FLOOR+15)-max(a[2],FLOOR)>.45:return True
        for q in lane['stack']:
            for b in boxes(q):
                if _ov(a,b)>.45 and min(a[3],b[3])-max(a[2],b[2])>.45:return True
    return False

def _landing_distance(lane,piece,d):
    """Swept downward collision against supports; no tunneling during a fast drop."""
    best=None
    surfaces=[(LANE/2-d['base']/2,LANE/2+d['base']/2,FLOOR,FLOOR+15)]
    for q in lane['stack']:surfaces.extend(boxes(q))
    for a in boxes(piece):
        for b in surfaces:
            if _ov(a,b)>1.15:
                delta=b[2]-a[3]
                if delta>=-.55:
                    delta=max(0.,delta)
                    if best is None or delta<best:best=delta
    return best

def _contacts(piece,stack,d):
    supports=[];intervals=[]
    cells=boxes(piece)
    others=[(None,(LANE/2-d['base']/2,LANE/2+d['base']/2,FLOOR,FLOOR+15))]
    for q in stack:
        if q['id']!=piece['id']:others.extend((q['id'],b) for b in boxes(q))
    for a in cells:
        for pid,b in others:
            if abs(a[3]-b[2])<1.35 and _ov(a,b)>1.15:
                intervals.append((max(a[0],b[0]),min(a[1],b[1])))
                if pid is not None and pid not in supports:supports.append(pid)
    return intervals,supports

def _unstable(lane,d):
    """Cartoon static-load model: each contact carries the center of gravity of its dependent pieces."""
    stack=lane['stack'];byid={q['id']:q for q in stack};contact={};children={q['id']:[] for q in stack}
    for q in stack:
        iv,supports=_contacts(q,stack,d);contact[q['id']]=iv
        for pid in supports:children[pid].append(q['id'])
    def descendants(pid):
        found=set();todo=[pid]
        while todo:
            i=todo.pop()
            if i in found:continue
            found.add(i);todo+=children.get(i,[])
        return found
    worst=None
    for q in stack:
        pid=q['id'];ids=descendants(pid);mass=sum(_mass(byid[i]) for i in ids);center=sum(_mass(byid[i])*com(byid[i]) for i in ids)/max(1,mass)
        iv=contact[pid]
        if not iv:margin=UNIT;direction=-1 if center<LANE/2 else 1
        else:
            lo=min(a for a,b in iv);hi=max(b for a,b in iv);left=lo-center;right=center-hi
            margin=max(left,right)-(d['tol']+(5 if q.get('kind')=='glue' else 0));direction=-1 if left>right else 1
        if margin>0 and (worst is None or margin>worst['margin']):
            worst=dict(ids=sorted(ids),direction=direction,margin=margin,pivot=q['x'],ttl=.48)
    return worst

def _score(lane,p,d):
    doomed=set(lane['unstable']['ids']) if lane['unstable'] else set()
    top=FLOOR
    for q in lane['stack']:
        if q['id'] not in doomed:top=min(top,q['y']+bounds(q)[2])
    height=max(0,FLOOR-top)
    p['stack_height']=int(round(height));p['score']=int(round(height/UNIT*10))
    step=min(3,int(height/(d['target']/4)))
    if step>lane['milestone']:
        lane.update(milestone=step,milestoneFlash=1.4)
        p['stack_milestone']=step
    p['stack_pieces']=len(lane['stack'])-len(doomed);p['stack_misses']=lane['misses']

def _debris(lane,piece,direction=1):
    # Visually tumble candy blocks away; no real-world rigid-body simulation required.
    q=dict(piece)
    q.update(vx=direction*(52+piece['id']%3*13),vy=-45.-piece['id']%4*9,angle=0.,spin=direction*(1.3+(piece['id']%4)*.23),life=2.0)
    lane['debris']=(lane['debris']+[q])[-18:]

def _miss(lane,p,d,direction=None):
    if lane['active'] is not None:
        q=lane['active'];_debris(lane,q,direction if direction is not None else (-1 if q['x']<LANE/2 else 1))
    lane.update(active=None,ghost_y=None,status='MISSED',spawn_wait=.38,flash=.5);lane['misses']+=1;p['stack_status']='Missed!';_score(lane,p,d)

def _settle(lane,p,d):
    q=lane['active']
    if not q:return
    lane['stack'].append(q);lane.update(active=None,ghost_y=None,spawn_wait=.44,placed=lane['placed']+1,flash=.44)
    wobble=_unstable(lane,d);lane['unstable']=wobble
    lane['status']='WOBBLE' if wobble else 'NICE';p['stack_status']='Wobble!' if wobble else 'Nice!'
    _score(lane,p,d)

def _rotate(lane,d):
    q=lane['active']
    if not q or lane['rotate_cd']>0:return False
    rot=(q['rot']+1)%4
    for offset in (0.,-5.,5.,-11.,11.,-19.,19.):
        candidate=dict(q,rot=rot,x=q['x']+offset)
        l,r,top,bottom=bounds(candidate);candidate['x']=_clamp(candidate['x'],2-l,LANE-2-r)
        if not _overlaps(lane,candidate,d):
            q.update(x=candidate['x'],rot=rot);lane['rotate_cd']=.13;return True
    lane['rotate_cd']=.10;return False

def _drop(lane,p,d):
    q=lane['active']
    if not q:return
    delta=_landing_distance(lane,q,d)
    if delta is None:
        q['y']=FLOOR+34;_miss(lane,p,d);return
    q['y']+=delta;_settle(lane,p,d)

def _move_x(lane,q,d,delta):
    if not delta:return
    n=max(1,int(abs(delta)/4)+1);l,r,top,bottom=bounds(q)
    for _ in range(n):
        x=_clamp(q['x']+delta/n,2-l,LANE-2-r)
        candidate=dict(q,x=x)
        if not _overlaps(lane,candidate,d):q['x']=x
        else:break

def _tick_lane(r,p,dt,t):
    d=r['data'];lane=d['lanes'].get(p['id'])
    if not lane:return
    lane['milestoneFlash']=max(0,lane['milestoneFlash']-dt)
    if lane['flash']>0:lane['flash']=max(0,lane['flash']-dt)
    for q in lane['debris']:
        q['life']-=dt;q['vx']*=max(0,1-dt*.2);q['vy']+=320*dt
        q['x']+=q['vx']*dt;q['y']+=q['vy']*dt;q['angle']+=q['spin']*dt
    lane['debris']=[q for q in lane['debris'] if q['life']>0 and q['y']<H+100]
    if p['finished']:return
    w=lane['unstable']
    if w:
        w['ttl']-=dt
        if w['ttl']<=0:
            doomed=set(w['ids'])
            for q in lane['stack']:
                if q['id'] in doomed:_debris(lane,q,w['direction'])
            lane['stack']=[q for q in lane['stack'] if q['id'] not in doomed]
            lane.update(unstable=None,spawn_wait=.38,status='MISSED',flash=.48)
            lane['misses']+=1;p['stack_status']='Oops!';_score(lane,p,d)
            # Remaining stack can lean after the first group falls; resolve another group.
            lane['unstable']=_unstable(lane,d)
            if lane['unstable']:lane['status']='WOBBLE'
        return
    if p['stack_height']>=d['target'] and not lane['active']:
        lane['hold']+=dt;lane['status']='TOP';p['stack_status']='Sky high!'
        if lane['hold']>=1.05:p['finished']=True
        return
    lane['hold']=0.
    lane['rotate_cd']=max(0,lane['rotate_cd']-dt)
    q=lane['active']
    dy=_clamp(p.get('dy',0),-1,1);dx=_clamp(p.get('dx',0),-1,1)
    up=dy<-.55
    if not q:
        lane['up']=up;lane['spawn_wait']-=dt
        if lane['spawn_wait']<=0:_spawn(d,lane,p)
        return
    if up and not lane['up']:_rotate(lane,d)
    lane['up']=up
    _move_x(lane,q,d,(dx*126+d['wind'])*dt)
    step=(d['speed']*(1.16 if q.get('kind')=='heavy' else 1.)+(260 if dy>.45 else 0))*dt
    dist=_landing_distance(lane,q,d);lane['ghost_y']=q['y']+dist if dist is not None else None
    if dist is not None and dist<=step+.001:
        q['y']+=dist;_settle(lane,p,d)
    else:
        q['y']+=step
        if q['y']+bounds(q)[2]>FLOOR+16:_miss(lane,p,d)

def tick(r,dt,t):
    if r['phase']!='playing':return
    d=r['data'];d['elapsed']+=dt;d['wind']=sin(d['elapsed']*.83)*d['wind_strength']
    ps=_ps(r)
    for p in ps:_tick_lane(r,p,min(.1,max(0,dt)),t)
    if r.get('format')=='teams':
        for team in (0,1):
            group=[p for p in ps if p.get('team')==team]
            if group and all(p['finished'] for p in group):_end(r,'Sky Stack complete!');return
    else:
        winners=[p for p in ps if p['finished']]
        if winners:
            best=max(winners,key=lambda p:p['score'])
            _end(r,best['name']+' reached the sky!');return

def action(r,p,a,t):
    if r['phase']!='playing' or p.get('finished'):return
    lane=r['data']['lanes'].get(p['id'])
    if not lane:return
    if a.get('kind') in ('drop','harddrop','slam'):_drop(lane,p,r['data'])
    else:_rotate(lane,r['data'])

def timeout(r):
    _end(r,'Cloud race complete! Tallest stable tower wins.')

def public(r,p,d):
    # Seed and bot-placement internals are unnecessary on clients.
    d.pop('seed',None)
    if not d.get('preview',True):
        for lane in d.get('lanes',{}).values():lane.pop('next',None)
    return d

def public_players(r,players):
    if not r.get('data',{}).get('preview',True):
        for p in players:p.pop('stack_next',None)
    return players

def bot_step(r,p,t):
    """Aim and rotate using visible stack geometry through the same player controls."""
    d=r['data'];lane=d['lanes'].get(p['id'])
    if not lane or p.get('finished'):return
    p['last_input']=t
    q=lane['active']
    if not q:p['dx']=p['dy']=0;return
    if p.get('stack_bot_piece')!=q['id']:
        p['stack_bot_piece']=q['id'];best=None
        level=r.get('bot_level','normal');noise={'easy':45,'normal':12,'hard':2}.get(level,12)
        rng=Random(d['seed']+q['id']*193+sum(ord(c) for c in p['id']))
        options=[]
        for rot in range(4):
            for xx in range(16,106,9):
                candidate=dict(q,rot=rot,x=float(xx));l,hi,top,btm=bounds(candidate)
                if candidate['x']+l<2 or candidate['x']+hi>LANE-2 or _overlaps(lane,candidate,d):continue
                delta=_landing_distance(lane,candidate,d)
                if delta is None:continue
                candidate['y']+=delta
                iv,_=_contacts(candidate,lane['stack']+[candidate],d)
                if not iv:continue
                center=com(candidate);lo=min(a for a,b in iv);hi=max(b for a,b in iv)
                if center<lo-d['tol'] or center>hi+d['tol']:continue
                height=FLOOR-(candidate['y']+top);margin=min(center-lo,hi-center)
                # Good support, center-biased stacking, and height. Easier bots make poorer choices.
                value=height*.44+margin*2.0-abs(center-LANE/2)*1.05+rng.uniform(-noise,noise)
                options.append((value,xx,rot))
        if options:
            value,xx,rot=max(options,key=lambda z:z[0])
        else:xx,rot=LANE/2,q['rot']
        p['stack_bot_target']=(float(xx),rot)
    xx,rot=p['stack_bot_target'];diff=xx-q['x']
    p['dx']=_clamp(diff/12,-1,1);p['dy']=0
    if q['rot']!=rot:_rotate(lane,d)
    elif abs(diff)<3.5:
        if r.get('bot_level','normal')!='hard':p['dy']=1
        else:_drop(lane,p,d)
