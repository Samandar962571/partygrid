"""Cosmic Bumpers — original, nonviolent toy paint-roller arena.

Players drive rounded toys, roll colorful floor tiles and perform a local paint
pop. Soft contact tags, moving rubber bumpers and charge pickups are arcade
game mechanics. No aimed/projectile or weapon mechanics.
"""
import math, random, secrets

MODES={'bump':('Cosmic Bumpers',65,2,8,'Roll colorful tiles, pop a paint ring, bump friends and collect charge stars. Most paint and tags wins!','moveAction',True)}
COLS,ROWS=20,10
CW,CH=46,42
X0,Y0=20,68
X1,Y1=X0+COLS*CW,Y0+ROWS*CH
R=21
POP_COOLDOWN=3.0
MAPS={
    'nebula':{
        'name':'Nebula Docks','wallCells':[(5,2,2,1),(13,7,2,1),(9,3,2,1),(9,6,2,1),(3,5,2,1),(15,4,2,1)],
        'bumpers':[(480,278,170,0,5.6,0.0),(111,278,0,106,4.5,1.8),(850,278,0,106,4.5,3.4)]},
    'candy':{
        'name':'Candy Comet','wallCells':[(4,2,2,2),(14,2,2,2),(4,6,2,2),(14,6,2,2)],
        'bumpers':[(480,278,0,128,4.6,0.0),(295,278,100,0,4.0,1.8),(665,278,100,0,4.0,4.1)]},
    'belt':{'name':'Asteroid Belt','wallCells':[(5,2,1,2),(14,6,1,2),(7,7,2,1),(12,2,2,1)],'bumpers':[(480,278,125,0,5.2,0.0),(111,278,0,90,4.4,1.2),(850,278,0,90,4.4,3.1)],'wells':[(340,278),(620,278)]},
    'moon':{'name':'Moon Park','wallCells':[(5,3,2,1),(13,6,2,1)],'bumpers':[(480,278,135,0,5.0,0.0),(111,278,0,85,5.4,1.1),(850,278,0,85,5.4,3.0)],'wells':[(480,155),(480,402)]},
    'orbit':{
        'name':'Orbit Park','wallCells':[(9,2,2,2),(9,6,2,2),(3,4,2,2),(15,4,2,2)],
        'bumpers':[(480,278,135,0,5.0,0.0),(285,174,0,70,4.2,1.3),(675,384,0,70,4.2,3.5)]},
}
PICKUPS=('rainbow','battery','zoom')
STARTS=[(1,1),(18,8),(18,1),(1,8),(8,1),(11,8),(11,1),(8,8)]

def clamp(x,a,b):return max(a,min(b,x))
def players(r):return list(r['players'].values())
def finish(r,message):r.update(phase='results',message=message,until=0)
def center(gx,gy):return X0+(gx+.5)*CW,Y0+(gy+.5)*CH
def _config(r):
    obj=r.get('game_config',{})
    obj=obj.get('bump',obj) if isinstance(obj,dict) else {}
    return obj if isinstance(obj,dict) else {}
def _map(v):
    if v=='random':return random.choice(list(MAPS))
    if v=='classic':return 'nebula'
    if v=='alternate':return 'candy'
    return v if isinstance(v,str) and v in MAPS else 'nebula'
def _unit(x,y):
    n=math.hypot(x,y)
    return (x/n,y/n) if n>1e-6 else (0.,0.)
def _free(d,x,y,radius=R):
    if not X0+radius<=x<=X1-radius or not Y0+radius<=y<=Y1-radius:return False
    for b in d['walls']:
        qx=clamp(x,b['x'],b['x']+b['w']);qy=clamp(y,b['y'],b['y']+b['h'])
        if (x-qx)**2+(y-qy)**2<radius*radius-.01:return False
    return True
def _same_team(r,p,q):return r.get('format')=='teams' and p.get('team')==q.get('team')
def _feedback(p,text,duration=.75):p.update(feedback=text,feedbackTime=duration)
def _fx(d,x,y,col,kind='pop',life=.65):
    d['effects'].append(dict(x=x,y=y,color=col,kind=kind,life=life,maxlife=life))
    if len(d['effects'])>28:del d['effects'][:-28]

def start(r):
    cfg=_config(r);mapid=_map(cfg.get('map'));spec=MAPS[mapid];power=cfg.get('powerups') is not False
    walls=[];blocked=set()
    for j,(gx,gy,nx,ny) in enumerate(spec['wallCells']):
        walls.append(dict(x=X0+gx*CW,y=Y0+gy*CH,w=nx*CW,h=ny*CH,style=j%3))
        for y in range(gy,gy+ny):
            for x in range(gx,gx+nx):blocked.add(y*COLS+x)
    movers=[]
    for i,(x,y,ax,ay,period,phase) in enumerate(spec['bumpers']):
        movers.append(dict(id=i,x=x,y=y,baseX=x,baseY=y,ampX=ax,ampY=ay,period=period,phase=phase,r=27))
    d=r['data'];d.update(map=mapid,mapName=spec['name'],cols=COLS,rows=ROWS,cw=CW,ch=CH,x0=X0,y0=Y0,
        tiles=[None]*(COLS*ROWS),walls=walls,blocked=sorted(blocked),bumpers=movers,pickups=[],
        elapsed=0.0,powerups=power,seed=secrets.randbits(32),pickupSeq=0,pickupClock=4.5,effects=[],
        tagLocks={},wells=[dict(x=x,y=y,r=90) for x,y in spec.get('wells',[])],zones=[dict(x=480,y=278,r=65,owner=None,charge=0.,cooldown=0.)],teamMode=r.get('format')=='teams')
    for i,p in enumerate(players(r)):
        x,y=center(*STARTS[i%len(STARTS)])
        # All configured spawn cells are free, with an extra defensive fallback.
        if not _free(d,x,y):
            x,y=next((center(gx,gy) for gy in range(ROWS) for gx in range(COLS) if _free(d,*center(gx,gy))),center(1,1))
        p.update(x=x,y=y,vx=0.,vy=0.,heading=0. if x<X0+COLS*CW/2 else math.pi,
            score=0,painted=0,tags=0,zonePoints=0,popChain=0,popChainTime=0.,trail=[],trailClock=0.0,popCooldown=0.,popFlash=0.,wideTime=0.,zoomTime=0.,
            feedback='',feedbackTime=0.,bumpFlash=0.,mapName=d['mapName'],powerups=power,alive=True,finished=False)
        _paint(r,p,x,y,34)
    if power:
        for _ in range(3):_spawn(r)
    _scores(r)

def _paint(r,p,x,y,radius=0):
    d=r['data'];tiles=d['tiles'];blocked=set(d['blocked'])
    minx=max(0,int(math.floor((x-radius-X0)/CW)));maxx=min(COLS-1,int(math.floor((x+radius-X0)/CW)))
    miny=max(0,int(math.floor((y-radius-Y0)/CH)));maxy=min(ROWS-1,int(math.floor((y+radius-Y0)/CH)))
    home_x=clamp(int((x-X0)//CW),0,COLS-1);home_y=clamp(int((y-Y0)//CH),0,ROWS-1)
    changed=0
    for gy in range(miny,maxy+1):
        for gx in range(minx,maxx+1):
            k=gy*COLS+gx;tx,ty=center(gx,gy)
            if k in blocked or (math.hypot(tx-x,ty-y)>radius and (gx,gy)!=(home_x,home_y)):continue
            owner=tiles[k]
            if owner==p['id']:continue
            other=r['players'].get(owner) if owner is not None else None
            if other and _same_team(r,p,other):continue
            tiles[k]=p['id'];changed+=1
    return changed

def _scores(r):
    counts={}
    for owner in r['data']['tiles']:
        if owner is not None:counts[owner]=counts.get(owner,0)+1
    for p in players(r):
        p['painted']=counts.get(p['id'],0)
        # Limit collision bonuses so circling to claim tiles remains meaningful.
        p['score']=p['painted']+min(6,p['tags'])*3+p['zonePoints']

def _spawn(r):
    d=r['data'];seq=d['pickupSeq'];d['pickupSeq']+=1
    rng=random.Random(d['seed']+seq*997)
    kind=PICKUPS[seq%len(PICKUPS)]
    for _ in range(70):
        gx=rng.randrange(1,COLS-1);gy=rng.randrange(1,ROWS-1);x,y=center(gx,gy)
        if not _free(d,x,y,18):continue
        if any(math.hypot(x-p['x'],y-p['y'])<57 for p in players(r)):continue
        if any(math.hypot(x-q['x'],y-q['y'])<76 for q in d['pickups']):continue
        if any(math.hypot(x-b['x'],y-b['y'])<45 for b in d['bumpers']):continue
        d['pickups'].append(dict(id=seq,kind=kind,x=x,y=y));return True
    return False

def _move(p,dx,dy,d):
    nx=clamp(p['x']+dx,X0+R,X1-R)
    ny=clamp(p['y']+dy,Y0+R,Y1-R)
    if _free(d,nx,p['y']):p['x']=nx
    else:p['vx']*=-.23
    if _free(d,p['x'],ny):p['y']=ny
    else:p['vy']*=-.23

def _collect(r,p,q):
    d=r['data'];kind=q['kind'];d['pickups'].remove(q)
    if kind=='rainbow':p['wideTime']=5.5;_feedback(p,'RAINBOW ROLLER!',1)
    elif kind=='battery':p['popCooldown']=0.;_feedback(p,'POP READY!',1)
    else:p['zoomTime']=4.0;_feedback(p,'ZOOM!',1)
    _fx(d,q['x'],q['y'],p['color'],'star',.8)

def _step(r,dt):
    d=r['data'];ps=players(r);d['elapsed']+=dt
    for b in d['bumpers']:
        a=d['elapsed']*math.tau/b['period']+b['phase'];b['x']=b['baseX']+b['ampX']*math.sin(a);b['y']=b['baseY']+b['ampY']*math.sin(a)
    for p in ps:
        for k in ('popCooldown','popFlash','wideTime','zoomTime','feedbackTime','bumpFlash','popChainTime'):
            p[k]=max(0.,p[k]-dt)
        dx,dy=p.get('dx',0.),p.get('dy',0.);n=max(1.,math.hypot(dx,dy));dx/=n;dy/=n
        speed=300 if p['zoomTime']>0 else 235
        a=1-math.exp(-dt*(12 if abs(dx)+abs(dy)>.05 else 15))
        p['vx']+=(speed*dx-p['vx'])*a;p['vy']+=(speed*dy-p['vy'])*a
        if math.hypot(p['vx'],p['vy'])>12:p['heading']=math.atan2(p['vy'],p['vx'])
        # Cartoon localized drift on space-themed maps.
        for well in d.get('wells',[]):
            xx,yy=well['x']-p['x'],well['y']-p['y'];dist=math.hypot(xx,yy)
            if 1<dist<well['r']:
                force=130*(1-dist/well['r']);p['vx']+=xx/dist*force*dt;p['vy']+=yy/dist*force*dt
        _move(p,p['vx']*dt,p['vy']*dt,d)
        # Soft circular rubber bumpers push toys outward rather than stopping play.
        for b in d['bumpers']:
            xx,yy=p['x']-b['x'],p['y']-b['y'];dist=math.hypot(xx,yy);rad=R+b['r']
            if dist<rad:
                ux,uy=_unit(xx,yy)
                if not (ux or uy):ux,uy=math.cos(p['heading']),math.sin(p['heading'])
                _move(p,ux*(rad-dist+1),uy*(rad-dist+1),d)
                toward=p['vx']*ux+p['vy']*uy
                if toward<130:
                    push=130-toward;p['vx']+=ux*push;p['vy']+=uy*push
                if p['bumpFlash']<=0:_feedback(p,'BOING!',.45);_fx(d,p['x'],p['y'],p['color'],'bounce',.38)
                p['bumpFlash']=.14
        _paint(r,p,p['x'],p['y'],54 if p['wideTime']>0 else 0)
        p['trailClock']+=dt
        if p['trailClock']>=.12:
            p['trailClock']=0
            if math.hypot(p['vx'],p['vy'])>30:p['trail']=(p['trail']+[[round(p['x'],1),round(p['y'],1)]])[-5:]
            elif p['trail']:p['trail'].pop(0)
        for q in d['pickups'][:]:
            if math.hypot(q['x']-p['x'],q['y']-p['y'])<32:_collect(r,p,q)
    # Capture a marked paint zone by being its sole occupant for 1.4 seconds.
    for z in d['zones']:
        z['cooldown']=max(0,z['cooldown']-dt)
        if z['cooldown']>0:continue
        members=[p for p in ps if math.hypot(p['x']-z['x'],p['y']-z['y'])<z['r']]
        if len(members)!=1:z.update(owner=None,charge=0.);continue
        p=members[0]
        if z['owner']!=p['id']:z.update(owner=p['id'],charge=0.)
        z['charge']+=dt
        if z['charge']>=1.4:
            p['zonePoints']+=4;z.update(cooldown=6.,charge=0.)
            _feedback(p,'ZONE +4!',.9);_fx(d,z['x'],z['y'],p['color'],'star',.8)
    # Pairwise soft contact tags; equal-speed friends both bounce, but a tag
    # point goes to the faster rolling toy. No player is harmed or removed.
    for i,p in enumerate(ps):
        for q in ps[i+1:]:
            dx=q['x']-p['x'];dy=q['y']-p['y'];dist=math.hypot(dx,dy)
            if dist>=R*2:continue
            ux,uy=_unit(dx,dy)
            if not (ux or uy):ux,uy=1.,0.
            rel=(p['vx']-q['vx'])*ux+(p['vy']-q['vy'])*uy
            speedp=math.hypot(p['vx'],p['vy']);speedq=math.hypot(q['vx'],q['vy'])
            push=(R*2-dist)*.52+.3
            _move(p,-ux*push,-uy*push,d);_move(q,ux*push,uy*push,d)
            if rel>8:
                impulse=rel*.65+24;p['vx']-=ux*impulse;p['vy']-=uy*impulse;q['vx']+=ux*impulse;q['vy']+=uy*impulse
            pair='|'.join(sorted((str(p['id']),str(q['id']))))
            if rel>52 and not _same_team(r,p,q) and d['tagLocks'].get(pair,0)<=0:
                d['tagLocks'][pair]=1.9
                winner=p if speedp>=speedq else q;other=q if winner is p else p
                winner['tags']+=1
                _paint(r,winner,(p['x']+q['x'])/2,(p['y']+q['y'])/2,57)
                _feedback(winner,'PAINT TAG!');_feedback(other,'BOING!',.45)
                _fx(d,(p['x']+q['x'])/2,(p['y']+q['y'])/2,winner['color'],'tag',.68)

def tick(r,dt,t):
    if r.get('phase')!='playing':return
    d=r['data'];dt=clamp(dt,0,.12)
    d['tagLocks']={pair:remaining-dt for pair,remaining in d['tagLocks'].items() if remaining>dt}
    d['effects']=[ev for ev in d['effects'] if ev['life']>dt]
    for ev in d['effects']:ev['life']-=dt
    d['pickupClock']-=dt
    if d['powerups'] and d['pickupClock']<=0:
        if len(d['pickups'])<4:_spawn(r)
        d['pickupClock']=4.0
    steps=max(1,math.ceil(dt/.022))
    for _ in range(steps):_step(r,dt/steps)
    _scores(r)

def action(r,p,a,t):
    if r.get('phase')!='playing' or not p.get('alive',True) or p.get('popCooldown',0)>0:return
    p['popCooldown']=POP_COOLDOWN;p['popFlash']=.6
    radius=120 if p['wideTime']>0 else 92
    count=_paint(r,p,p['x'],p['y'],radius)
    chain=p.get('popChain',0)+1 if p.get('popChainTime',0)>0 else 1
    if count>=3:
        p['popChain']=min(5,chain);p['popChainTime']=6.5
        if chain>=3:p['zonePoints']+=1
    else:p['popChain']=0;p['popChainTime']=0.
    _feedback(p,('CHAIN '+str(p['popChain'])+'! ' if p['popChain']>1 else 'PAINT POP! ')+'+'+str(count),.8)
    _fx(r['data'],p['x'],p['y'],p['color'],'pop',.62)
    _scores(r)

def timeout(r):
    ps=players(r)
    if not ps:finish(r,'Paint party complete!');return
    _scores(r)
    if r['data'].get('teamMode'):
        totals=[sum(p['score'] for p in ps if p.get('team')==team) for team in (0,1)]
        finish(r,'Paint party tied!' if totals[0]==totals[1] else ('Electric' if totals[0]>totals[1] else 'Sunset')+' team covers the arena!')
    else:
        top=max(p['score'] for p in ps);leaders=[p for p in ps if p['score']==top]
        finish(r,'Shared first place!' if len(leaders)>1 else leaders[0]['name']+' wins the color party!')
