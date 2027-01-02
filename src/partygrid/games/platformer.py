"""Original side-view cartoon platform physics for PartyGrid.
The marker in Bomb Tag is a fictional countdown token, not a real device.
"""
import math, random
W,H=960,540
R=17
def clamp(x,a,b):return max(a,min(b,x))
def approach(a,b,delta):return min(a+delta,b) if a<b else max(a-delta,b)
def players(r):return list(r['players'].values())
def pt(x,y,w,kind='stone',**kw):return dict(x=x,y=y,w=w,kind=kind,**kw)
def finish(r,msg):r.update(phase='results',message=msg,until=0)
def event(d,t,kind,x,y,color='#fff',name=''):
    d.setdefault('events',[]).append(dict(kind=kind,x=x,y=y,color=color,name=name,time=t))
    d['events']=d['events'][-36:]
def spawn(p,x,y,t,cp=0):
    p.pop('_jump_buffer_until',None)
    p.update(x=x,y=y,vx=0.,vy=0.,grounded=True,ground_id='',jumps_left=2,facing=1 if x<W/2 else -1,dash_until=0.,dash_ready=0.,drop_until=0.,jump_latch=False,checkpoint=cp,landed_time=t,finished=False,alive=True,shield_until=0.,freeze_until=0.)
def reset_timer(d,t):
    total=random.randint(40,60);d.update(boom=t+total,countdown=total,immune=t+1.1,round=d.get('round',0)+1)
TAG_MAPS=('classic','moon','garden','neon','ice','cloud','candy')
TAG_TITLES={'classic':'Crystal Cavern','moon':'Moon Garden','garden':'Jungle Bounce','neon':'Neon Metro','ice':'Frost Factory','cloud':'Sky Islands','candy':'Candy Rush'}
def tag_map(name,t):
    # All geometry uses generous one-way floating platforms; every arena has a safe floor.
    layouts={
      'classic':[(24,391,218),(324,409,210),(706,391,230),(160,279,209),(595,278,205),(25,158,182),(394,177,185),(758,153,177)],
      'moon':[(35,408,170),(280,370,146),(545,408,170),(770,376,170),(126,253,160),(410,214,155),(693,258,188),(35,116,150),(760,115,150)],
      'garden':[(15,412,200),(380,395,200),(745,412,200),(130,310,150),(650,310,150),(290,220,160),(510,220,160),(50,127,157),(755,127,155)],
      'neon':[(30,405,235),(370,405,220),(695,405,235),(80,295,175),(705,295,175),(320,216,320),(15,133,200),(745,133,200)],
      'ice':[(22,418,275),(365,390,230),(665,418,275),(100,274,225),(635,274,225),(318,156,324)],
      'cloud':[(50,430,110),(285,430,135),(540,430,135),(800,430,110),(170,325,140),(400,305,160),(650,325,140),(55,202,150),(375,175,210),(755,202,150)],
      'candy':[(20,405,170),(245,355,140),(410,430,140),(575,355,140),(770,405,170),(85,249,185),(380,240,200),(690,249,185),(300,115,150),(515,115,150)]
    }
    platforms=[pt(0,505,960,'ground',id='floor')]
    platforms += [pt(x,y,w,'stone',id='p'+str(i)) for i,(x,y,w) in enumerate(layouts[name])]
    lifts={
     'classic':[(395,318,142,73,5.9)],
     'moon':[(320,305,110,104,6.8)],
     'garden':[(410,298,140,78,5.1)],
     'neon':[(380,318,126,140,4.4),(385,114,126,118,5.6)],
     'ice':[(401,290,145,90,6.5)],
     'cloud':[(350,245,118,170,5.2),(409,116,110,133,6.3)],
     'candy':[(400,330,130,105,4.8)]
    }
    for i,(x,y,w,a,period) in enumerate(lifts[name]):platforms.append(pt(x,y,w,'lift',id='lift'+str(i),base=x,amp=a,period=period))
    # Extra vertical lift gives the cartoon arenas both horizontal and vertical
    # routes. Every deck is still a generous one-way platform with a safe floor.
    vertical={
      'classic':(282,199,96,34,5.2),'moon':(586,198,92,36,5.8),
      'garden':(215,160,105,32,5.5),'neon':(596,169,90,31,5.1),
      'ice':(210,165,92,38,6.4),'cloud':(245,213,94,31,5.9),
      'candy':(140,162,96,34,4.9)
    }
    vx,vy,vw,va,vperiod=vertical[name]
    platforms.append(pt(vx,vy,vw,'lift',id='vertical',base_y=vy,amp=va,period=vperiod,axis='y'))
    springs={'classic':[(300,505),(660,505)],'garden':[(300,505),(660,505)],'cloud':[(225,505),(735,505)],'candy':[(480,505)]}.get(name,[])
    pads=[dict(x=x,y=y,kind='spring') for x,y in springs]
    if name=='neon':pads.extend([dict(x=160,y=505,kind='boost'),dict(x=800,y=505,kind='boost')])
    return platforms,pads
def setup_tag_map(r,name,t,respawn=False):
    d=r['data'];platforms,pads=tag_map(name,t)
    d.update(map=name,map_title=TAG_TITLES[name],platforms=platforms,pads=pads,started=t,pickups=[],next_pickup=t+3.5,
             gravity=1240 if name=='moon' else 1430 if name=='cloud' else 1580,
             traction=.42 if name=='ice' else 1.,portals=[dict(x=130,y=488),dict(x=830,y=488)] if name=='neon' else [])
    if respawn:
        alive=[p for p in players(r) if p['alive']]
        # Spawn alternating sides on floor then spread onto accessible lower platforms.
        spots=[(112,488),(848,488)]
        for b in platforms[1:]:spots.append((b['x']+b['w']/2,b['y']-R))
        for i,p in enumerate(alive):spawn(p,*spots[i%len(spots)],t);p.update(speed_until=0,spring_ready=0,boost_ready=0,_portal_ready=0,_wall_jump_ready=0)
def start_tag(r,t):
    d=r['data'];ps=players(r)
    conf=r.get('game_config',{}).get('tag',{})
    requested=conf.get('map','classic')
    rotation=requested=='rotation'
    map_name=random.choice(TAG_MAPS) if requested in ('random','rotation') else requested
    if map_name not in TAG_MAPS:map_name='classic'
    d.update(holder=random.choice(ps)['id'],round=0,events=[],last_event='ROUND START',rotation=rotation,
             powerups=conf.get('powerups',True) is not False,transfer_count=0)
    setup_tag_map(r,map_name,t,True);reset_timer(d,t)
    # One 40–60 second countdown per elimination. Passing never resets it.
    r['until']=t+65*(len(ps)-1)+15
def update_tag_pickups(r,t):
    d=r['data']
    if not d.get('powerups'):return
    if t>=d.get('next_pickup',0) and len(d['pickups'])<3:
        plat=random.choice([b for b in d['platforms'] if b['kind']!='lift'])
        x=clamp(plat['x']+random.uniform(.28,.72)*plat['w'],25,W-25);y=plat['y']-32
        if not any(math.hypot(x-q['x'],y-q['y'])<65 for q in d['pickups']):
            d['pickups'].append(dict(x=x,y=y,kind=random.choice(['speed','dash','spring','shield','freeze']),expires=t+16))
        d['next_pickup']=t+5.5
    for q in d['pickups'][:]:
        if t>=q['expires']:d['pickups'].remove(q);continue
        candidates=[p for p in players(r) if p['alive'] and math.hypot(p['x']-q['x'],p['y']-q['y'])<32]
        p=min(candidates,key=lambda p:(math.hypot(p['x']-q['x'],p['y']-q['y']),p['id'])) if candidates else None
        if p:
            if q['kind']=='speed':p['speed_until']=t+4.5
            elif q['kind']=='dash':p['dash_ready']=t
            elif q['kind']=='shield':
                p['shield_until']=t+10.
                d['last_event']=p['name']+' found a shield!'
            elif q['kind']=='freeze':
                frozen=[]
                for other in players(r):
                    if other is p or not other['alive']:continue
                    if r.get('format')=='teams' and other.get('team')==p.get('team'):continue
                    if math.hypot(other['x']-p['x'],other['y']-p['y'])<240:
                        other['freeze_until']=max(other.get('freeze_until',0),t+1.3)
                        frozen.append(other)
                        event(d,t,'freeze',other['x'],other['y'],'#b7f5ff',other['name'])
                d['last_event']=p['name']+' used a frosty power-up!'
            else:p['jumps_left']=2;p['vy']=-650;p['grounded']=False;p['ground_id']=''
            d['pickups'].remove(q);event(d,t,'pickup',q['x'],q['y'],p['color'],q['kind'])
def start_race(r,t):
    d=r['data'];d.update(platforms=[
       pt(0,500,192,'ground',id='r0',cp=0),
       pt(240,446,172,id='r1',cp=1),
       pt(466,382,177,id='r2',cp=2),
       pt(700,319,260,id='r3',cp=3),
       pt(150,374,100,'bonus',id='s1'),
       pt(370,306,114,'bonus',id='s2'),
       pt(592,238,112,'bonus',id='s3')
    ],finish_line=875,events=[],last_event='SPRINT!',started=t)
    for i,p in enumerate(players(r)):spawn(p,26+(i%8)*19,483,t)
def update_platforms(d,t):
    delta={}
    for b in d.get('platforms',[]):
        if 'base' in b:
            old=b['x'];b['x']=b['base']+math.sin((t-d.get('started',t))*2*math.pi/b['period'])*b['amp']
            delta[b['id']]=(b['x']-old,0.)
        elif 'base_y' in b:
            old=b['y'];b['y']=b['base_y']+math.sin((t-d.get('started',t))*2*math.pi/b['period'])*b['amp']
            delta[b['id']]=(0.,b['y']-old)
    return delta
def jump(r,p,t):
    if p['jumps_left']<=0:
        # Cartoon wall rebound: a limited once-per-wall-contact rescue, not an extra free jump.
        side=1 if p['x']<=R+2 else -1 if p['x']>=W-R-2 else 0
        if r.get('mode')=='tag' and not p.get('grounded') and side and t>=p.get('_wall_jump_ready',0):
            p.update(vx=side*285,vy=-535,facing=side,x=clamp(p['x']+side*6,R,W-R),_wall_jump_ready=t+1.1)
            event(r['data'],t,'wall',p['x'],p['y'],p['color'])
        if not p.get('grounded') and p.get('vy',0)>0:
            p['_jump_buffer_until']=t+.10
        return
    p.pop('_jump_buffer_until',None)
    p['vy']=-635 if p['jumps_left']==2 else -590;p['jumps_left']-=1;p['grounded']=False;p['ground_id']=''
    event(r['data'],t,'jump',p['x'],p['y']+R,p['color'])
def dash(r,p,t):
    if t<p.get('dash_ready',0):return
    if abs(p.get('dx',0))>.12:p['facing']=1 if p['dx']>0 else -1
    p['dash_until']=t+.24;p['dash_ready']=t+3.1;p['vy']*=.20
    event(r['data'],t,'dash',p['x'],p['y'],p['color'])
def action(r,p,a,t):
    if r.get('mode')=='tag' and t<p.get('freeze_until',0):return
    kind=a.get('kind','dash')
    if kind=='jump':jump(r,p,t)
    elif kind=='drop':
        if p.get('grounded') and p.get('ground_id')!='floor':p['drop_until']=t+.27;p['y']+=6;p['grounded']=False
    elif kind=='dash':dash(r,p,t)
def step(r,p,dt,t,delta,race=False):
    if not p['alive'] or p['finished']:return
    d=r['data'];plats=d['platforms']
    dx=clamp(p.get('dx',0),-1,1);dy=clamp(p.get('dy',0),-1,1)
    # Lift passengers move with both axes. A frozen mascot rides its deck but
    # cannot jump or sprint until the brief cartoon ice effect expires.
    if p.get('grounded'):
        shift=delta.get(p.get('ground_id'),(0.,0.))
        if not isinstance(shift,(tuple,list)):shift=(shift,0.)
        p['x']=clamp(p['x']+shift[0],R,W-R);p['y']+=shift[1]
    if not race and t<p.get('freeze_until',0):
        p['vx']=p['vy']=0.;p['jump_latch']=dy<-.65;return
    if abs(dx)>.12:p['facing']=1 if dx>0 else -1
    # Up on a stick/D-pad is a jump edge; explicit Jump button also works.
    if dy<-.65 and not p.get('jump_latch'):jump(r,p,t);p['jump_latch']=True
    elif dy>-.35:p['jump_latch']=False
    if dy>.7 and p.get('grounded') and p.get('ground_id') not in ('floor','r0'):p['drop_until']=t+.25;p['y']+=7;p['grounded']=False
    active_dash=t<p.get('dash_until',0)
    speed=270
    if not race and t<p.get('speed_until',0):speed*=1.28
    if not race and p['id']==d.get('holder') and d.get('boom',t+60)-t<12:speed*=1.10
    target=p['facing']*510 if active_dash else dx*speed
    accel=2400 if p['grounded'] else 1550
    if abs(dx)<.08 and not active_dash:accel=2600 if p['grounded'] else 750
    if not race and p['grounded']:accel*=d.get('traction',1)
    p['vx']=target if active_dash else approach(p['vx'],target,accel*dt)
    p['x']=clamp(p['x']+p['vx']*dt,R,W-R)
    old_bottom=p['y']+R
    p['vy']=min(760,p['vy']+(480 if active_dash else d.get('gravity',1580) if not race else 1580)*dt)
    new_y=p['y']+p['vy']*dt;new_bottom=new_y+R
    landed=None
    if p['vy']>=0:
        possible=[b for b in plats if p['x']+R*.68>b['x'] and p['x']-R*.68<b['x']+b['w'] and old_bottom<=b['y']+4 and new_bottom>=b['y'] and (t>=p.get('drop_until',0) or b['kind']=='ground')]
        if possible:landed=min(possible,key=lambda b:b['y'])
    was_ground=p['grounded'];p['grounded']=False
    if landed:
        p['y']=landed['y']-R;p['vy']=0.;p['grounded']=True;p['ground_id']=landed['id'];p['jumps_left']=2
        if not was_ground:
            p['landed_time']=t;event(d,t,'land',p['x'],landed['y'],p['color'])
        if t<=p.pop('_jump_buffer_until',-1):
            jump(r,p,t)
        if race and 'cp'in landed and landed['cp']>p['checkpoint']:
            p['checkpoint']=landed['cp'];event(d,t,'checkpoint',p['x'],p['y'],p['color'],p['name'])
    else:p['y']=max(-R,new_y);p['ground_id']=''
    if not race and p['grounded']:
        for pad in d.get('pads',[]):
            if abs(p['x']-pad['x'])<33 and abs(p['y']+R-pad['y'])<8:
                if pad['kind']=='spring' and t>=p.get('spring_ready',0):
                    p.update(vy=-760,grounded=False,ground_id='',jumps_left=2,spring_ready=t+1.1)
                    event(d,t,'pickup',pad['x'],pad['y']-8,p['color'],'BOUNCE')
                elif pad['kind']=='boost' and t>=p.get('boost_ready',0):
                    p['speed_until']=t+3;p['boost_ready']=t+4
    if not race and t>=p.get('_portal_ready',0) and p.get('grounded'):
        portals=d.get('portals',[])
        if len(portals)==2:
            for i,q in enumerate(portals):
                if math.hypot(p['x']-q['x'],p['y']-q['y'])<27:
                    dest=portals[1-i];p.update(x=dest['x'],y=dest['y'],vx=0.,_portal_ready=t+2.5)
                    event(d,t,'portal',p['x'],p['y'],p['color']);break
    if p['y']>H+55:
        if race:
            b=next((v for v in plats if v.get('cp')==p.get('checkpoint',0)),plats[0]);p.update(x=b['x']+24,y=b['y']-R,vx=0.,vy=0.,grounded=True,jumps_left=2,ground_id=b['id']);event(d,t,'land',p['x'],p['y']+R,p['color'])
        else:p.update(x=W/2,y=488,vx=0.,vy=0.,grounded=True,jumps_left=2)
def tick_tag(r,dt,t):
    d=r['data'];delta=update_platforms(d,t)
    for p in players(r):step(r,p,dt,t,delta)
    update_tag_pickups(r,t)
    d['events']=[e for e in d.get('events',[]) if t-e['time']<.9]
    alive=[p for p in players(r) if p['alive']]
    if len(alive)<=1:finish(r,(alive[0]['name']+' is the last player standing!') if alive else 'No players left.');return
    holder=next((p for p in alive if p['id']==d.get('holder')),None)
    if holder is None:
        d['holder']=random.choice(alive)['id'];d['immune']=t+1.1;return
    if t>=d['boom']:
        holder['alive']=False;alive.remove(holder);event(d,t,'out',holder['x'],holder['y'],holder['color'],holder['name']);d['last_event']=holder['name']+' is out!'
        for p in alive:p['score']+=1
        if len(alive)==1:finish(r,alive[0]['name']+' wins!');return
        d['holder']=random.choice(alive)['id'];reset_timer(d,t)
        for p in alive:p.update(shield_until=0.,freeze_until=0.)
        if d.get('rotation'):
            setup_tag_map(r,random.choice([m for m in TAG_MAPS if m!=d['map']]),t,True);d['last_event']='New arena: '+d['map_title']
    elif t>=d['immune']:
        near=[p for p in alive if p is not holder and abs(p['x']-holder['x'])<35 and abs(p['y']-holder['y'])<32]
        if near:
            receiver=min(near,key=lambda p:math.hypot(p['x']-holder['x'],p['y']-holder['y']))
            if receiver.get('shield_until',0)>t:
                receiver['shield_until']=0.;d['immune']=t+.65
                d['last_event']='Shield blocked the pass!'
                event(d,t,'shield',receiver['x'],receiver['y'],'#a8ffcf',receiver['name'])
            else:
                d.update(holder=receiver['id'],immune=t+.85,last_event='Passed to '+receiver['name'],transfer_count=d.get('transfer_count',0)+1)
                event(d,t,'swap',(holder['x']+receiver['x'])/2,(holder['y']+receiver['y'])/2,receiver['color'],receiver['name'])
def tick_race(r,dt,t):
    d=r['data']
    for p in players(r):
        step(r,p,dt,t,{},True)
        if not p['finished'] and p['x']>=d['finish_line'] and p['grounded'] and p['checkpoint']==3:
            p['finished']=True;p['score']+=5;event(d,t,'finish',p['x'],p['y'],p['color'],p['name'])
    d['events']=[e for e in d.get('events',[]) if t-e['time']<.9]
