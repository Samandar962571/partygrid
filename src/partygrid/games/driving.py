"""Original arcade-only racing, bumper-car tag and soccer for PartyGrid."""
import math, random

CONTROLLER_KEYS=('goldenGoal','bankSpark','targetScore','teamMode','teamTotal')

MODES = {
    'race': ('Neon Circuit Racing', 100, 2, 8, 'Three fast laps. Follow numbered gates, recharge Nitro on cyan pads and race to the finish.', 'moveAction', False),
    'turbo': ('Turbo Tag', 75, 2, 8, 'Catch the glowing spark, dodge or bump rivals, and recharge Boost on the glowing pads.', 'moveAction', True),
    'soccer': ('Soccer Shuffle', 100, 2, 8, 'Bouncy arcade football. Dribble and tap Kick near the ball to make a super shot!', 'moveAction', True),
}
W,H=960,540
CX,CY,RX,RY=480,270,351,176
GATES=(-math.pi/2,0,math.pi/2,math.pi)
TOTAL_GATES=12
BOOST_COOLDOWN=3.4
KICK_COOLDOWN=.62
TEAMS=('#54c9ff','#ff7788')
TRACKS={
    'classic':dict(name='Neon Circuit',rx=351,ry=176,inner=.72,outer=1.20,padAngles=(-math.pi/4,math.pi/4,3*math.pi/4,-3*math.pi/4)),
    'night':dict(name='Midnight Sprint',rx=330,ry=180,inner=.80,outer=1.18,padAngles=(-math.pi/3,math.pi/3)),
    'coast':dict(name='Sunset Coast',rx=350,ry=162,inner=.62,outer=1.24,padAngles=(-math.pi/4,math.pi/4,3*math.pi/4,-3*math.pi/4)),
    # Shape modulation is shared with the Canvas outline and gate positions.
    # Modest amplitudes keep both rails inside the fixed 960x540 arena.
    'city':dict(name='City Switchbacks',rx=330,ry=166,inner=.73,outer=1.21,shape=.075,lobes=3,phase=.45,padAngles=(-.82,.64,2.11,-2.6)),
    'desert':dict(name='Dune Loop',rx=338,ry=157,inner=.68,outer=1.22,shape=.11,lobes=2,phase=.8,padAngles=(-.33,1.1,2.65,-1.95)),
    'snow':dict(name='Frost Bend',rx=329,ry=168,inner=.74,outer=1.20,shape=.086,lobes=3,phase=2.3,padAngles=(-.9,.88,2.45,-2.35)),
    'neon':dict(name='Neon Clover',rx=326,ry=160,inner=.68,outer=1.24,shape=.092,lobes=4,phase=.3,padAngles=(-.62,.62,2.3,-2.22)),
}
TURBO_MAPS={
    'classic':('Arcade Coliseum',[(270,170,100,70),(590,300,100,70)],[(480,270),(115,270),(845,270)]),
    'cross':('Crossways',[(430,120,100,55),(330,246,300,48),(430,370,100,55)],[(130,270),(830,270),(600,125),(360,420)]),
    'open':('Open Circuit',[],[(480,270),(115,270),(845,270),(480,125),(480,415)]),
    'stadium':('Spark Stadium',[(250,218,102,76),(608,218,102,76)],[(138,270),(822,270),(480,130),(480,415)]),
    'ice':('Frost Rink',[(378,200,80,56),(502,300,80,56)],[(130,184),(830,354),(480,135),(480,410)]),
    'construction':('Toy Workshop',[(290,200,115,52),(555,290,115,52),(430,374,100,35)],[(180,270),(780,270),(480,135),(480,455)]),
}
SOCCER_MAPS={
    'classic':dict(name='Stadium',goalMin=198,goalMax=342,friction=.78,rebound=.75),
    'street':dict(name='Street Court',goalMin=210,goalMax=330,friction=.90,rebound=.86),
    'wide':dict(name='Wide Goals',goalMin=177,goalMax=363,friction=.71,rebound=.67),
    'ice':dict(name='Ice Arena',goalMin=198,goalMax=342,friction=.93,rebound=.91),
}
def _config(r):
    c=r.get('game_config',{})
    c=c.get(r['mode'],c) if isinstance(c,dict) else {}
    return c if isinstance(c,dict) else {}
def _choice(v,vals,default):
    vals=list(vals)
    if v=='alternate':return vals[1]
    if v=='random':return random.choice(vals)
    return v if isinstance(v,str) and v in vals else default
def _integer(v,vals,default):return v if type(v) is int and v in vals else default

def clamp(x,a,b): return max(a,min(b,x))
def finish(r,message):
    r.update(phase='results',message=message,until=0)
def unit(dx,dy):
    n=math.hypot(dx,dy)
    return (dx/n,dy/n) if n>1e-7 else (0,0)
def point_angle(x,y,track=None):
    track=track or TRACKS['classic'];return math.atan2((y-CY)/track['ry'],(x-CX)/track['rx'])
def _radial(track,a):
    return 1+track.get('shape',0)*math.cos(track.get('lobes',0)*a+track.get('phase',0))
def _track_point(track,a,lane=1.):
    f=lane*_radial(track,a)
    return CX+track['rx']*math.cos(a)*f,CY+track['ry']*math.sin(a)*f

def angle_dist(a,b):
    return abs((a-b+math.pi)%(2*math.pi)-math.pi)
def input_dir(p):
    try: x,y=float(p.get('dx',0)),float(p.get('dy',0))
    except (ValueError,TypeError): return 0,0
    if not (math.isfinite(x) and math.isfinite(y)):return 0,0
    n=math.hypot(x,y)
    return (x/max(1,n),y/max(1,n))
def players(r):return list(r['players'].values())

def start(r):
    d=r['data'];mode=r['mode'];ps=players(r);cfg=_config(r);power=cfg.get('powerups') is not False
    for p in ps:
        p.update(vx=0,vy=0,heading=0,trail=[],drifting=False,boostCooldown=0.0,boostTime=0.0,kickCooldown=0.0,kickBuffer=0.0,kickNear=False,shotCharge=0.0,padCooldown=0.0,kicks=0,feedback='',feedbackTime=0.0,score=0,finished=False,alive=True,itemShield=0.,slickTime=0.,drafting=False,goalieDive=0.,goalieCooldown=0.)
    if mode=='race':
        mapid=_choice(cfg.get('map'),TRACKS,'classic');tr=TRACKS[mapid];rx,ry=tr['rx'],tr['ry']
        laps=_integer(cfg.get('laps'),(1,2,3,5),3)
        d.update(elapsed=0.0,map=mapid,mapName=tr['name'],track={k:tr[k] for k in ('rx','ry','inner','outer','shape','lobes','phase') if k in tr},laps=laps,totalGates=laps*4,powerups=power,
                 steeringAssist=cfg.get('steeringAssist') is True,
                 boostPads=[dict(zip(('x','y'),_track_point(tr,a))) for a in tr['padAngles']] if power else [],
                 gates=[dict(zip(('x','y','angle'),(*_track_point(tr,a),a))) for a in GATES],order=[],
                 items=[dict(zip(('x','y','kind','wait'),(*_track_point(tr,a),kind,0.))) for a,kind in ((-2.,'shield'),(.22,'nitro'),(2.08,'slick'))] if power else [],slicks=[])
        for i,p in enumerate(ps):
            # Stagger the starting grid in two lanes but behind the same first checkpoint.
            a=math.pi-.26*(i//2)
            q=tr['inner']+.11 if i%2==0 else tr['outer']-.12
            sx,sy=_track_point(tr,a,q)
            p.update(x=sx,y=sy,heading=-math.pi/2,gate=0,lap=0,score=0,
                     drift=0.0,drifting=False,lapStart=0.0,lastLap=0.0,bestLap=0.0,trail=[],trailClock=0.0,lapTarget=laps,mapName=tr['name'],powerups=power)
    elif mode=='turbo':
        mapid=_choice(cfg.get('map'),TURBO_MAPS,'classic');name,blocks,pads=TURBO_MAPS[mapid]
        d.update(map=mapid,mapName=name,powerups=power,bankSpark=cfg.get('bankSpark') is True,targetScore=_integer(cfg.get('turboTarget'),(0,15,25,40),0),teamMode=r.get('format')=='teams',teamTotal=[0,0],bankZone={'x':220 if mapid=='cross' else 480,'y':270,'r':52},holder=random.choice(ps)['id'] if ps else None,lockTime=1.15,sparkTime=0.0,
                 chargePads=[dict(x=x,y=y,wait=0.0) for x,y in pads] if power else [],
                 blocks=[dict(x=x,y=y,w=w,h=h) for x,y,w,h in blocks],portals=[dict(x=90,y=105),dict(x=870,y=435)] if power else [])
        for i,p in enumerate(ps):
            a=math.tau*i/max(1,len(ps))
            p.update(x=CX+330*math.cos(a),y=CY+190*math.sin(a),heading=a+math.pi,holdTime=0.0,sparkCarry=0.,banked=0.,portalCooldown=0.0,stun=0.0,mapName=name,powerups=power)
    elif mode=='soccer':
        if {p.get('team') for p in ps}!={0,1}:
            for i,p in enumerate(ps):p['team']=i%2
        mapid=_choice(cfg.get('map'),SOCCER_MAPS,'classic');rules=SOCCER_MAPS[mapid]
        d.update(map=mapid,mapName=rules['name'],powerups=power,ballSpeed={'slow':.85,'normal':1.,'fast':1.18}.get(cfg.get('ballSpeed'),1.),goalMin=rules['goalMin'],goalMax=rules['goalMax'],friction=rules['friction'],rebound=rules['rebound'],
                 goals=[0,0],goldenGoal=False,ball=dict(x=CX,y=CY,vx=0.0,vy=0.0,flash=0.0,lastTouch=None,bend=0.),pause=.75,lastTeam=-1,
                 goalLimit=_integer(cfg.get('goalLimit'),(3,5,7),3 if len(ps)==2 else 5))
        _soccer_reset(r)

def _soccer_reset(r):
    d=r['data']
    d['ball'].update(x=CX,y=CY,vx=0.0,vy=0.0,flash=0.0,lastTouch=None,bend=0.)
    counts=[0,0]
    for p in players(r):
        team=0 if p.get('team')==0 else 1
        count=counts[team];counts[team]+=1
        p.update(goalLimit=d['goalLimit'],mapName=d['mapName'],powerups=d['powerups'],x=(270 if team==0 else 690)+(count//2)*(-115 if team==0 else 115),
                 y=(190+count%2*160),vx=0.0,vy=0.0,heading=0 if team==0 else math.pi,
                 kickCooldown=0.0,kickBuffer=0.0,kickNear=False,shotCharge=0.0,boostCooldown=0.0,boostTime=0.0,goalieDive=0.0,goalieCooldown=0.0)

def _smooth_move(p,dt,maxspeed,accel=12,direction=None):
    dx,dy=direction if direction is not None else input_dir(p)
    # A short boost can launch an already-facing toy car, even when a phone
    # player briefly lifts the movement thumb. Ordinary release brakes quickly.
    if p.get('boostTime',0)>0 and abs(dx)+abs(dy)<.05:
        dx,dy=math.cos(p.get('heading',0)),math.sin(p.get('heading',0))
    drag=1-math.exp(-dt*(accel if abs(dx)+abs(dy)>.05 else 15))
    p['vx']+=(dx*maxspeed-p.get('vx',0))*drag
    p['vy']+=(dy*maxspeed-p.get('vy',0))*drag
    if math.hypot(p['vx'],p['vy'])>12:p['heading']=math.atan2(p['vy'],p['vx'])
    return p['x']+p['vx']*dt,p['y']+p['vy']*dt
def _track_bound(nx,ny,track=None):
    tr=track or TRACKS['classic'];rx,ry=tr['rx'],tr['ry'];lo,hi=tr['inner'],tr['outer']
    dx=(nx-CX)/rx;dy=(ny-CY)/ry;q=math.hypot(dx,dy)
    if q<1e-8:return _track_point(tr,0,lo)
    scale=_radial(tr,math.atan2(dy,dx));lo*=scale;hi*=scale
    if q<lo or q>hi:
        q2=clamp(q,lo,hi)
        return CX+rx*dx/q*q2,CY+ry*dy/q*q2
    return nx,ny
def _turbo_bound(p,nx,ny,d):
    nx=clamp(nx,34,W-34);ny=clamp(ny,66,H-34)
    for b in d['blocks']:
        if b['x']-20<nx<b['x']+b['w']+20 and b['y']-20<ny<b['y']+b['h']+20:
            if not b['x']-20<p['x']<b['x']+b['w']+20:nx=p['x'];p['vx']*= -.3
            else:ny=p['y'];p['vy']*= -.3
    return nx,ny

def _feedback(p,text,duration=.7):
    p['feedback']=text;p['feedbackTime']=duration

def _recharge(p):
    p['boostCooldown']=0.0
    p['boostTime']=max(p.get('boostTime',0),.36)
    p['padCooldown']=2.5
    _feedback(p,'NITRO READY!')

def _kick(p,ball,d=None,ps=()):
    dx=ball['x']-p['x'];dy=ball['y']-p['y']
    di=math.hypot(dx,dy)
    if di>65:return False
    ux,uy=unit(dx,dy)
    if ux==0 and uy==0:ux,uy=math.cos(p.get('heading',0)),math.sin(p.get('heading',0))
    # Aim-assisted arcade kick. Moving in roughly the same direction as the
    # ball blends toward the stick direction without shooting through a player.
    ax,ay=unit(*input_dir(p))
    if ax*ux+ay*uy>.55:ux,uy=unit(ux*.48+ax*.52,uy*.48+ay*.52)
    ball['x']=p['x']+ux*max(31,di);ball['y']=p['y']+uy*max(31,di)
    p['kicks']=p.get('kicks',0)+1
    powered=(d is None or d.get('powerups',True)) and (p['kicks']%3==0 or p.get('shotCharge',0)>=.85)
    speed=690 if powered else 565
    # A directionally aligned teammate receives a softer assisted pass.
    if not powered:
        for q in ps:
            if q is p or q.get('team')!=p.get('team'):continue
            tx,ty=q['x']-ball['x'],q['y']-ball['y'];dist=math.hypot(tx,ty)
            if 65<dist<280 and ax*(tx/dist)+ay*(ty/dist)>.96 and ux*(tx/dist)+uy*(ty/dist)>.75:
                ux,uy=tx/dist,ty/dist;speed=430;break
    # A lateral joystick input adds a gentle, decaying arcade bend to a
    # powered shot. In-line passes continue to use the familiar trajectory.
    bend=clamp(ux*ay-uy*ax,-1,1)*1.4 if powered else 0.
    actual=speed*(d.get('ballSpeed',1.) if d else 1.)
    ball.update(vx=ux*actual,vy=uy*actual,flash=.35 if powered else .22,lastTouch=p['id'],bend=bend)
    p['kickCooldown']=KICK_COOLDOWN;p['kickBuffer']=0;p['shotCharge']=0.0
    _feedback(p,('CURVE SHOT!' if abs(bend)>.45 else 'POWER SHOT!') if powered else 'PASS!' if speed==430 else 'SUPER KICK!',.55)
    return True

def tick(r,dt,t):
    if r.get('phase')!='playing':return
    d=r['data'];mode=r['mode'];ps=players(r)
    dt=clamp(dt,0,.15)
    for p in ps:
        for k in ('boostCooldown','boostTime','kickCooldown','kickBuffer','padCooldown','feedbackTime','itemShield','slickTime','goalieDive','goalieCooldown'):
            p[k]=max(0.0,p.get(k,0.0)-dt)
    if mode=='race':
        d['elapsed']+=dt
        for item in d.get('items',[]):item['wait']=max(0.,item['wait']-dt)
        for slick in d.get('slicks',[]):slick['time']-=dt
        d['slicks']=[s for s in d.get('slicks',[]) if s['time']>0]
        for p in ps:
            if p.get('finished'): continue
            dx,dy=input_dir(p)
            speed=math.hypot(p['vx'],p['vy'])
            # Cartoon slip meter: turning while rolling builds a free arcade boost.
            turn=abs(dx*p['vy']-dy*p['vx'])/max(speed,1)
            p['drifting']=speed>100 and turn>.40 and not p['boostTime']
            p['drift']=clamp(p['drift']+dt*(.85 if p['drifting'] else -.14),0,1)
            if p['drift']>=1:
                p['drift']=0;_recharge(p);_feedback(p,'DRIFT BOOST!',.9)
            # Drafting is a small arcade reward for following another racer.
            ax,ay=unit(p['vx'],p['vy'])
            p['drafting']=bool(speed>85 and d.get('powerups') and any(q is not p and not q.get('finished') and 42<math.hypot(q['x']-p['x'],q['y']-p['y'])<108 and ax*math.cos(q.get('heading',0))+ay*math.sin(q.get('heading',0))>.78 and ax*(q['x']-p['x'])+ay*(q['y']-p['y'])>math.hypot(q['x']-p['x'],q['y']-p['y'])*.87 for q in ps))
            direction=None
            if d.get('steeringAssist') and abs(dx)+abs(dy)>.05:
                tr=d.get('track') or TRACKS['classic'];a=point_angle(p['x'],p['y'],tr)
                tx,ty=unit(-tr['rx']*math.sin(a),tr['ry']*math.cos(a))
                if tx*dx+ty*dy>.40:direction=unit(dx*.82+tx*.18,dy*.82+ty*.18)
            nx,ny=_smooth_move(p,dt,(335 if p['boostTime'] else 250 if p['drafting'] else 225)*(.67 if p['slickTime'] else 1),7 if p['drifting'] or d.get('map')=='snow' else 10,direction)
            p['x'],p['y']=_track_bound(nx,ny,d.get('track'))
            for item in d.get('items',[]):
                if item['wait']<=0 and math.hypot(p['x']-item['x'],p['y']-item['y'])<22:
                    item['wait']=6.
                    if item['kind']=='nitro':_recharge(p);_feedback(p,'ITEM BOOST!',.8)
                    elif item['kind']=='shield':p['itemShield']=8.;_feedback(p,'SHIELD!',.8)
                    else:
                        a=point_angle(p['x'],p['y'],d.get('track'));sx,sy=_track_point(d['track'],a-.18)
                        d['slicks']=(d.get('slicks',[])+[{'x':sx,'y':sy,'owner':p['id'],'time':3.5}])[-12:]
                        _feedback(p,'SLICK TILE!',.8)
                    break
            if p.get('slickTime',0)<=0:
                for slick in d.get('slicks',[]):
                    if slick['owner']!=p['id'] and slick['time']>0 and math.hypot(p['x']-slick['x'],p['y']-slick['y'])<25:
                        if p['itemShield']>0:p['itemShield']=0.;_feedback(p,'SHIELD SAVED!',.75)
                        else:p['slickTime']=.72;_feedback(p,'SLIPPED!',.75)
                        slick['time']=0.;break
            p['trailClock']+=dt
            if p['trailClock']>=.09:
                p['trailClock']=0
                if p['drifting'] or p['boostTime']:p['trail']=(p['trail']+[[round(p['x'],1),round(p['y'],1),round(p['heading'],2)]])[-8:]
                elif p['trail']:p['trail'].pop(0)
            if p['padCooldown']<=0 and any(math.hypot(p['x']-a['x'],p['y']-a['y'])<24 for a in d.get('boostPads',[])):
                _recharge(p)
            gate=p['gate'];angle=point_angle(p['x'],p['y'],d.get('track'))
            if angle_dist(angle,GATES[gate])<.22:
                p['score']+=1
                p['gate']=(gate+1)%4
                p['lap']=p['score']//4
                if gate==3:
                    p['lastLap']=round(d['elapsed']-p['lapStart'],2)
                    p['bestLap']=min(p['bestLap'] or p['lastLap'],p['lastLap'])
                    p['lapStart']=d['elapsed']
                _feedback(p,'FINAL LAP!' if gate==3 and p['lap']==d['laps']-1 else 'LAP '+str(p['lap'])+' COMPLETE!' if gate==3 else 'CHECKPOINT!',.85)
                if p['score']>=d.get('totalGates',TOTAL_GATES):
                    p['finished']=True
                    d['order'].append(p['id'])
                    # Finishers rank above later finishers while tournament scores remain nonnegative.
                    p['score']=d.get('totalGates',TOTAL_GATES)+max(1,len(ps)-len(d['order'])+1)
                    if len(d['order'])==1:
                        finish(r,f"{p['name']} takes the chequered flag!")
                        return
    elif mode=='turbo':
        d['lockTime']=max(0,d['lockTime']-dt)
        d['sparkTime']+=dt
        for a in d.get('chargePads',[]):a['wait']=max(0,a['wait']-dt)
        holder=r['players'].get(d.get('holder'))
        if not holder and ps:
            holder=random.choice(ps);d['holder']=holder['id'];d['lockTime']=1
        for p in ps:
            p['portalCooldown']=max(0,p['portalCooldown']-dt);p['stun']=max(0,p['stun']-dt)
            speed=355 if p['boostTime'] else (188 if p is holder else 226)
            nx,ny=_smooth_move(p,dt,speed*(.62 if p['stun'] else 1),7 if d.get('map')=='ice' else 12)
            p['x'],p['y']=_turbo_bound(p,nx,ny,d)
            portals=d.get('portals',[])
            if p['portalCooldown']<=0:
                for i,g in enumerate(portals):
                    if math.hypot(p['x']-g['x'],p['y']-g['y'])<24:
                        target=portals[1-i];p.update(x=target['x'],y=target['y'],portalCooldown=3.0)
                        _feedback(p,'WARP!',.7);break
            for a in d.get('chargePads',[]):
                if a['wait']<=0 and p['padCooldown']<=0 and math.hypot(p['x']-a['x'],p['y']-a['y'])<25:
                    _recharge(p);a['wait']=4.0
                    if p is holder and (d.get('bankSpark') or d.get('map') in ('stadium','ice','construction')):p['itemShield']=5.;_feedback(p,'SPARK SHIELD!',.9)
                    break
        if holder:
            holder['holdTime']+=dt
            if d.get('bankSpark'):
                holder['sparkCarry']+=dt
                z=d['bankZone']
                if holder['sparkCarry']>=1.5 and math.hypot(holder['x']-z['x'],holder['y']-z['y'])<z['r']:
                    holder['banked']+=holder['sparkCarry'];holder['sparkCarry']=0.
                    _feedback(holder,'SPARK BANKED!',.85)
                holder['score']=int(holder['banked']*10)
            else:holder['score']=int(holder['holdTime']*10)
            if d.get('teamMode'):
                d['teamTotal']=[sum(q['score'] for q in ps if q.get('team')==i) for i in (0,1)]
            score=d['teamTotal'][holder['team']] if d.get('teamMode') else holder['score']
            if d.get('targetScore') and score>=d['targetScore']*10:
                finish(r,('Blue team' if holder['team']==0 else 'Pink team')+' banks the win!' if d.get('teamMode') else holder['name']+' wins the Spark Cup!');return
            if not d['lockTime']:
                hits=[p for p in ps if p is not holder and (not d.get('teamMode') or p['team']!=holder['team']) and math.hypot(p['x']-holder['x'],p['y']-holder['y'])<42]
                if hits:
                    if holder.get('itemShield',0)>0:
                        holder['itemShield']=0.;d['lockTime']=.7;_feedback(holder,'SHIELD SAVED!',.8);return
                    new=min(hits,key=lambda p:math.hypot(p['x']-holder['x'],p['y']-holder['y']))
                    d['holder']=new['id'];d['lockTime']=1.1
                    holder['sparkCarry']=0.
                    _feedback(new,'SPARK CLAIMED!',1.1);_feedback(holder,'TAGGED!',.7)
                    # Bumper-toy recoil visually separates the two cars and
                    # prevents the immediate re-tag collision from feeling sticky.
                    ux,uy=unit(new['x']-holder['x'],new['y']-holder['y'])
                    if not (ux or uy):ux,uy=math.cos(new['heading']),math.sin(new['heading'])
                    new['vx']+=ux*76;new['vy']+=uy*76
                    holder['vx']-=ux*100;holder['vy']-=uy*100
                    holder['stun']=.35;holder['boostCooldown']=min(holder['boostCooldown'],.65)
    elif mode=='soccer':
        if d['pause']>0:
            d['pause']=max(0,d['pause']-dt);return
        ball=d['ball']
        ball['flash']=max(0,ball.get('flash',0)-dt)
        for p in ps:
            nx,ny=_smooth_move(p,dt,365 if p['goalieDive'] else 241,11 if d.get('map')=='ice' else 15)
            p['x'],p['y']=clamp(nx,28,W-28),clamp(ny,72,H-27)
            vx=ball['x']-p['x'];vy=ball['y']-p['y'];di=math.hypot(vx,vy)
            p['kickNear']=di<=65
            p['shotCharge']=clamp(p['shotCharge']+dt*(1 if p['kickNear'] and p['kickCooldown']<=0 else -1.5),0,1)
            if p['kickBuffer']>0 and p['kickCooldown']<=0 and p['kickNear']:
                if _kick(p,ball,d,ps):continue
            # Do not erase the clean shot on the very next contact frame.
            contact=36 if p.get('goalieDive') else 29
            if di<contact and not (ball['flash']>.1 and ball.get('lastTouch')==p['id']):
                ux,uy=unit(vx,vy)
                if not (ux or uy):ux=1 if p.get('team')==0 else -1
                ball['x']=p['x']+ux*contact;ball['y']=p['y']+uy*contact
                incoming=ball['vx']*ux+ball['vy']*uy
                impulse=max(28,p['vx']*ux+p['vy']*uy,incoming*.75)
                ball['vx']=ux*impulse*.98+p['vx']*.18
                ball['vy']=uy*impulse*.98+p['vy']*.18
                ball['lastTouch']=p['id']
                if p.get('goalieDive'):_feedback(p,'GOALIE SAVE!',.7)
                ball['bend']=0.
        bend=ball.get('bend',0.)
        if abs(bend)>.015:
            a=bend*dt;vx,vy=ball['vx'],ball['vy']
            ball['vx']=vx*math.cos(a)-vy*math.sin(a);ball['vy']=vx*math.sin(a)+vy*math.cos(a)
            ball['bend']=bend*math.exp(-dt*2.7)
        ball['x']+=ball['vx']*dt;ball['y']+=ball['vy']*dt
        ball['vx']*=d.get('friction',.78)**dt;ball['vy']*=d.get('friction',.78)**dt
        if math.hypot(ball['vx'],ball['vy'])<7:ball['vx']=ball['vy']=0.0
        if ball['y']<65 or ball['y']>H-18:
            ball['y']=clamp(ball['y'],65,H-18);ball['vy']*=-.73;ball['bend']=0.
        if d.get('goalMin',198)<ball['y']<d.get('goalMax',342) and (ball['x']<20 or ball['x']>W-20):
            team=1 if ball['x']<20 else 0
            d['goals'][team]+=1;d['lastTeam']=team;d['pause']=1.3
            for p in ps:p['score']=d['goals'][p.get('team',0)]
            if d.get('goldenGoal') or d['goals'][team]>=d['goalLimit']:
                finish(r,('Blue' if team==0 else 'Pink')+' team wins!')
                return
            _soccer_reset(r)
        elif ball['x']<20 or ball['x']>W-20:
            ball['x']=clamp(ball['x'],20,W-20);ball['vx']*=-d.get('rebound',.75)

def action(r,p,a,t):
    if r.get('phase')!='playing' or not p.get('alive',True) or p.get('finished'):return
    mode=r['mode'];d=r['data']
    if mode in ('race','turbo') and p.get('boostCooldown',0)<=0:
        p['boostTime']=.92;p['boostCooldown']=BOOST_COOLDOWN
        _feedback(p,'BOOST!',.55)
    elif mode=='soccer' and not d['pause'] and p.get('kickCooldown',0)<=0:
        # Short leniency window makes mobile taps register when the ball is
        # just outside reach and enters the kick radius on the next ticks.
        if not _kick(p,d['ball'],d,players(r)):
            dx,dy=input_dir(p);own_end=(p.get('team')==0 and p['x']<280) or (p.get('team')==1 and p['x']>680)
            if own_end and abs(dx)+abs(dy)>.25 and p.get('goalieCooldown',0)<=0:
                p['goalieDive']=.34;p['goalieCooldown']=2.8;_feedback(p,'GOALIE DIVE!',.65)
            else:p['kickBuffer']=.25

def timeout(r):
    d=r['data'];ps=players(r)
    if r['mode']=='soccer':
        a,b=d['goals']
        if a==b and not d.get('goldenGoal'):
            d['goldenGoal']=True;r['until']+=25;d['pause']=1.3;d['lastTeam']=-1;_soccer_reset(r);return
        finish(r,'Buzzer! Match tied.' if a==b else ('Blue' if a>b else 'Pink')+' team wins at the buzzer!')
    elif r['mode']=='turbo' and d.get('teamMode'):
        a,b=[sum(p['score'] for p in ps if p.get('team')==i) for i in (0,1)]
        finish(r,'Time up! Teams tied.' if a==b else ('Blue' if a>b else 'Pink')+' team wins!')
    elif ps:
        rank=sorted(ps,key=lambda p:p['score'],reverse=True)
        if len(rank)>1 and rank[0]['score']==rank[1]['score']:finish(r,'Time up! Shared first place.')
        else:finish(r,rank[0]['name']+' wins at the buzzer!')
    else:finish(r,'Time up!')
