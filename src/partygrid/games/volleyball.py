"""Slime Volleyball: original, non-contact cartoon arcade sport."""
import math, random

CONTROLLER_KEYS=('rally','record','wind')
MODES={'volley':('Slime Volleyball',105,2,8,'Jump, bounce the ball over the net and score when it touches the other side. First to the target wins.','moveAction',True)}
W,H=960,540
FLOOR=478
NET_X=480
NET_W=10
PLAYER_R=31
BALL_R=16
COURTS={
    'beach':{'gravity':575,'netTop':304,'jump':425,'name':'Sunset Beach'},
    'garden':{'gravity':650,'netTop':288,'jump':455,'name':'Garden Court'},
    'space':{'gravity':465,'netTop':293,'jump':380,'name':'Moon Dome'},
    'rooftop':{'gravity':540,'netTop':291,'jump':420,'name':'Rooftop Rally','wind':38},
    'snow':{'gravity':610,'netTop':299,'jump':438,'name':'Snow Court','wind':24},
}

def clamp(x,a,b):return max(a,min(b,x))
def players(r):return list(r['players'].values())
def finish(r,msg):r.update(phase='results',message=msg,until=0)
def _config(r):
    cfg=r.get('game_config',{})
    cfg=cfg.get('volley',cfg) if isinstance(cfg,dict) else {}
    return cfg if isinstance(cfg,dict) else {}
def _choice(v,vals,default):
    vals=list(vals)
    if v=='alternate':return vals[1]
    if v=='random':return random.choice(vals)
    return v if isinstance(v,str) and v in vals else default
def _target(v,default):
    return v if type(v) is int and v in (3,5,7,11) else default

def start(r):
    ps=players(r)
    if {p.get('team') for p in ps}!={0,1}:
        for i,p in enumerate(ps):p['team']=i%2
    cfg=_config(r);court=_choice(cfg.get('map'),COURTS,'beach');rules=COURTS[court]
    d=r['data']
    factor={'low':.82,'normal':1.,'high':1.15}.get(cfg.get('gravity'),1.)
    d.update(map=court,mapName=rules['name'],gravity=rules['gravity']*factor,netTop=rules['netTop'],jump=rules['jump']*math.sqrt(factor),
        ballRadius={'small':13,'normal':16,'large':20}.get(cfg.get('ballSize'),BALL_R),
        wind=rules.get('wind',0),windClock=0.,
        goals=[0,0],goalLimit=_target(cfg.get('goalLimit'),5 if len(ps)==2 else 7),
        floor=FLOOR,powerups=cfg.get('powerups') is not False,pause=0,lastTeam=-1,rally=0,record=0,
        serve=random.randrange(2),ball=dict(x=0.0,y=0.0,vx=0.0,vy=0.0,flash=0.0,lastTouch=None),notice='Get ready!')
    for p in ps:
        p.update(score=0,alive=True,finished=False,vx=0.0,vy=0.0,grounded=True,jumpLatch=False,
                 jumpBuffer=0.0,spike=0.0,dive=0.0,skillCooldown=0.0,hitLock=0.0,hits=0,spikeMeter=0.,feedback='',feedbackTime=0.0,goalLimit=d['goalLimit'],
                 mapName=d['mapName'])
    _serve(r)

def _serve(r):
    d=r['data'];counts=[0,0]
    for p in players(r):
        team=p['team'];i=counts[team];counts[team]+=1
        x=250+(i%2)*124-(i//2)*90
        if team==1:x=W-x
        p.update(role=('NET' if i%2 else 'BACK') if len(players(r))>=4 else '',x=x,y=FLOOR-PLAYER_R,vx=0.,vy=0.,grounded=True,jumpBuffer=0.,jumpLatch=False,hitLock=0.)
    side=d['serve'];ball=d['ball']
    # Automatic high looping serve prevents dead rounds and gives both teams time to move.
    ball.update(x=225 if side==0 else W-225,y=202,vx=215 if side==0 else -215,vy=-340,
                flash=0.0,lastTouch=None)
    d['rally']=0;d['pause']=.75;d['notice']='Serve!'

def _move(p,dt,d):
    dx=p.get('dx',0);dy=p.get('dy',0)
    p['jumpBuffer']=max(0,p.get('jumpBuffer',0)-dt)
    p['hitLock']=max(0,p.get('hitLock',0)-dt)
    for k in ('spike','dive','skillCooldown'):p[k]=max(0,p.get(k,0)-dt)
    p['feedbackTime']=max(0,p.get('feedbackTime',0)-dt)
    if dy<-.65 and not p.get('jumpLatch'):p['jumpBuffer']=.16;p['jumpLatch']=True
    elif dy>-.35:p['jumpLatch']=False
    if p['grounded'] and p['jumpBuffer']>0:
        p['vy']=-d['jump'];p['grounded']=False;p['jumpBuffer']=0.
    target=clamp(dx,-1,1)*(365 if p['dive'] else 250)
    accel=(8 if abs(dx)>.1 else 10) if d.get('map')=='snow' else (13 if abs(dx)>.1 else 19)
    p['vx']+=(target-p['vx'])*(1-math.exp(-dt*accel))
    lo,hi=(PLAYER_R,NET_X-NET_W/2-PLAYER_R) if p['team']==0 else (NET_X+NET_W/2+PLAYER_R,W-PLAYER_R)
    p['x']=clamp(p['x']+p['vx']*dt,lo,hi)
    p['vy']+=d['gravity']*dt
    p['y']+=p['vy']*dt
    if p['y']>=FLOOR-PLAYER_R:
        p['y']=FLOOR-PLAYER_R;p['vy']=0.;p['grounded']=True

def _bounce(p,b,d):
    dx=b['x']-p['x'];dy=b['y']-p['y'];n=math.hypot(dx,dy)
    radius=d.get('ballRadius',BALL_R);total=PLAYER_R+radius
    if n>=total or p['hitLock']>0:return
    if n<.01:ux,uy=0.,-1.
    else:ux,uy=dx/n,dy/n
    # A ball landing on the top or rounded flanks gets a generous upward rebound.
    # Relative motion from a jumping slime gives a little extra lift.
    if uy>.35:uy=-.42
    dot=(b['vx']-p['vx'])*ux+(b['vy']-p['vy'])*uy
    if dot>20 and uy<0:return
    force=clamp(280+max(0,-dot)*.38+max(0,-p['vy'])*.17,300,500)
    b['x']=p['x']+ux*(total+1);b['y']=min(FLOOR-radius,p['y']+uy*(total+1))
    b['vx']=clamp(ux*force+p['vx']*.48,-500,500)
    b['vy']=-clamp(335+abs(uy)*105+max(0,-p['vy'])*.16,365,535)
    # Centered hits still send the rally somewhere useful.
    if abs(b['vx'])<35:b['vx']=50 if p['team']==0 else -50
    p['hitLock']=.18;p['hits']+=1;d['rally']+=1;d['record']=max(d['record'],d['rally'])
    spiking=p['spike']>0 and not p['grounded'] and b['y']<d['netTop']-radius-30
    super_spike=d['powerups'] and spiking and p.get('spikeMeter',0)>=.95
    if spiking:
        b['vx']=(620 if super_spike else 510)*(1 if p['team']==0 else -1)
        b['vy']=(185 if super_spike else 120) if abs(b['x']-NET_X)<140 else -170
        p['spike']=0.0
    if super_spike:p['spikeMeter']=0.
    elif d['powerups']:p['spikeMeter']=min(1.,p.get('spikeMeter',0)+.34)
    powered=d['powerups'] and p['hits']%3==0 and not super_spike
    if powered:
        b['vx']=clamp(b['vx']*1.24,-590,590);b['vy']=max(-610,b['vy']*1.13)
    b.update(flash=.30 if super_spike else .24 if powered or spiking else .10,lastTouch=p['id'])
    p['feedback']='SUPER SPIKE!' if super_spike else 'SPIKE!' if spiking else 'SUPER BOUNCE!' if powered else 'NICE HIT!'
    p['feedbackTime']=.9 if super_spike else .8 if powered else .4

def _point(r,side):
    d=r['data'];team=1-side
    d['goals'][team]+=1;d['lastTeam']=team;d['serve']=team
    for p in players(r):p['score']=d['goals'][p['team']]
    d['notice']='Blue point!' if team==0 else 'Pink point!'
    if d['goals'][team]>=d['goalLimit']:
        finish(r,('Blue' if team==0 else 'Pink')+' team wins!');return
    # Keep scored rally visible during a brief celebration, then serve.
    d['pause']=1.35;d['ball']['vx']=d['ball']['vy']=0.

def _step(r,dt):
    d=r['data'];b=d['ball'];ps=players(r);radius=d.get('ballRadius',BALL_R)
    d['windClock']=d.get('windClock',0.)+dt
    if d['windClock']>=8:
        d['windClock']-=8;d['wind']=-d.get('wind',0)
    for p in ps:_move(p,dt,d)
    b['flash']=max(0,b.get('flash',0)-dt)
    ox,oy=b['x'],b['y']
    b['vy']=min(690,b['vy']+d['gravity']*dt);b['vx']=clamp(b['vx']+d.get('wind',0)*dt,-650,650)
    b['x']+=b['vx']*dt;b['y']+=b['vy']*dt
    if b['x']<radius or b['x']>W-radius:
        b['x']=clamp(b['x'],radius,W-radius);b['vx']*=-.91
    if b['y']<radius+47:b['y']=radius+47;b['vy']=abs(b['vy'])*.77
    nt=d['netTop'];left=NET_X-NET_W/2-radius;right=NET_X+NET_W/2+radius
    if left<b['x']<right and b['y']+radius>nt:
        if oy+radius<=nt+3 and b['vy']>=0:
            b['y']=nt-radius;b['vy']=-abs(b['vy'])*.72-18
        elif ox<=left or (ox<NET_X and b['vx']>0):
            b['x']=left;b['vx']=-abs(b['vx'])*.82
        elif ox>=right or b['vx']<0:
            b['x']=right;b['vx']=abs(b['vx'])*.82
    for p in ps:_bounce(p,b,d)
    if b['y']+radius>=FLOOR:
        _point(r,0 if b['x']<NET_X else 1)

def tick(r,dt,t):
    if r.get('phase')!='playing':return
    d=r['data'];dt=clamp(dt,0,.12)
    if d['pause']>0:
        d['pause']=max(0,d['pause']-dt)
        for p in players(r):
            p['feedbackTime']=max(0,p.get('feedbackTime',0)-dt)
        if d['pause']<=0 and d['lastTeam']>=0:
            d['lastTeam']=-1;_serve(r)
        return
    # Substeps avoid missed collisions when a slow TV/mobile client is connected.
    steps=max(1,math.ceil(dt/.012))
    for _ in range(steps):
        _step(r,dt/steps)
        if r.get('phase')!='playing' or d['pause']>0:break

def action(r,p,a,t):
    if r.get('phase')!='playing' or r['data'].get('pause',0)>0 or not p.get('alive',True):return
    if p.get('skillCooldown',0)<=0:
        if not p.get('grounded'):
            p['spike']=.30;p['skillCooldown']=.7
            p.update(feedback='SUPER SPIKE READY!' if r['data']['powerups'] and p.get('spikeMeter',0)>=.95 else 'SPIKE READY!',feedbackTime=.35);return
        if p.get('dy',0)>.45:
            p['dive']=.45;p['skillCooldown']=1.1
            p.update(feedback='DIVE!',feedbackTime=.5);return
    p['jumpBuffer']=.17
    if p.get('grounded'):
        p['vy']=-r['data']['jump'];p['grounded']=False;p['jumpBuffer']=0.

def timeout(r):
    d=r['data'];a,b=d['goals']
    finish(r,'Buzzer! Match tied.' if a==b else ('Blue' if a>b else 'Pink')+' team wins at the buzzer!')
