"""PartyGrid: dependency-free multiplayer server, run Python 3.10+."""
import json, math, os, random, secrets, string, threading, time, socket, ipaddress, functools, gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from copy import deepcopy
from html import escape
from qrencoder import QRCode, QRErrorCorrectLevel
import importlib
import platformer
import v7_room

ROOT=Path(__file__).resolve().parent/'web'
W,H=960,540
MODES={
'color':('Color Clash',50,2,8,'Paint the floor and trigger a Splash to claim nearby tiles.','moveAction',True),
'kitchen':('Chaos Kitchen',70,2,8,'Collect ingredients and serve recipes together.','moveAction',False),
'golf':('Mini Golf Battle',120,2,8,'Aim, roll and sink your ball in the fewest shots.','tap',True),
'party':('Stickman Party',65,2,8,'Jump through a platform sprint, dodge falling tiles, and memorize a pattern.','moveAction',True),
'mystery':('Mystery Manor',75,3,8,'Collect clues and vote for the secret saboteur.','move',False),
'draw':('Draw & Decode',60,2,8,'Draw a secret word and let your friends guess.','draw',False),
'gravity':('Gravity Race',65,2,8,'Flip gravity and sprint past the obstacles.','moveAction',True),
'tag':('Bomb Tag',480,2,8,'Jump, double jump and dash across platforms. Pass the marker before a random 40–60 second countdown.','moveAction',True)}
EXTRA={}
for module in ('extra_drive','extra_table','extra_party','v7_party','v7_table','v7_sports','v8_table','v8_stack','v8_bump'):
    try:
        mod=importlib.import_module(module)
    except ModuleNotFoundError as e:
        if e.name!=module:raise
        continue
    MODES.update(mod.MODES)
    EXTRA.update({k:mod for k in mod.MODES})
AVATARS=['robot','cat','frog','fox','panda','alien','ninja','ghost','bear','dog','owl','rabbit','unicorn','octopus','tiger','penguin','star','crown','dragon','wizard']
DEFAULT_NAMES=['Electric','Sunset']

COLORS=['#5ce7f0','#ff756f','#a8f070','#ffce65','#ad96ff','#ff86ca','#70aaff','#f4f8ff']
FOODS=['tomato','cheese','lettuce','bread']; WORDS=['rocket','pizza','umbrella','cat','castle','robot','guitar','train','tree','snowman','octopus','camera']
rooms={}; lock=threading.RLock()
def now():return time.monotonic()
@functools.lru_cache(maxsize=1)
def lan_ips():
    try:
        ips=[ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if ipaddress.IPv4Address(ip).is_private and not ipaddress.IPv4Address(ip).is_loopback and not ip.startswith('169.254.')]
        return sorted(set(ips),key=lambda ip: (not ip.startswith('192.168.'),ip))
    except OSError:return []
def clamp(x,a,b):return min(b,max(a,x))
def dist(a,b):return math.hypot(a['x']-b['x'],a['y']-b['y'])
def point(x,y,**kw):return dict(x=x,y=y,**kw)
def code():return ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
def player(name,color,avatar='robot',display=False):return dict(id=secrets.token_hex(4),token=secrets.token_urlsafe(24),name=name,color=color,x=0,y=0,dx=0,dy=0,last=now(),last_input=0,score=0,alive=True,carry=None,action=False,avatar=avatar,display=display,team=0)
def auth(r,token):
    if not r:return None
    members=list(r['players'].values())+list(r.get('spectators',{}).values())+([r['display']] if r.get('display') else [])
    return next((p for p in members if secrets.compare_digest(p['token'],token)),None)
def can_play(r,mode):
    if mode not in MODES:return False
    if any(p.get('bot') for p in r['players'].values()) and mode not in v7_room.BOT_MODES:return False
    meta=MODES[mode];n=len(r['players'])
    return meta[2]<=n<=meta[3] and (r.get('format')!='teams' or (meta[6] and n%2==0))
def assign_teams(r):
    ps=gameplayers(r)
    if r.get('team_shuffle'):random.shuffle(ps)
    for i,p in enumerate(ps):p['team']=i%2
def new_tournament(r):
    r['tournament']={'round':0,'target':r.get('round_count',3),'points':{p['id']:0 for p in gameplayers(r)},'history':[],'winner':None,'ties':[]}
def next_tournament_mode(r):
    prior=r['tournament']['history']
    options=[m for m in MODES if can_play(r,m)]
    if not options:raise ValueError('No eligible game for this room')
    fresh=[m for m in options if m not in [x['mode'] for x in prior[-3:]]]
    return random.choice(fresh or options)
def finalize(r):
    if r['phase']!='results' or r.get('scored'):return
    r['scored']=True
    ps=gameplayers(r)
    if ps:
        high=max(p['score'] for p in ps)
        for p in ps:
            p['matches']=p.get('matches',0)+1;p['wins']=p.get('wins',0)+int(p['score']==high and sum(q['score']==high for q in ps)==1)
        r['mvp']=[p['id'] for p in ps if p['score']==high]
        r['votes']={}
    if r.get('format')=='teams':
        scores=[sum(p['score'] for p in ps if p['team']==team) for team in (0,1)]
        r['team_result']=scores
        r['message']=(r['message']+' • '+('Teams tied' if scores[0]==scores[1] else DEFAULT_NAMES[0 if scores[0]>scores[1] else 1]+' team wins!'))
    if r.get('format')=='tournament':
        t=r['tournament'];rank=sorted(ps,key=lambda p:-p['score']);prior=None;points=0
        for i,p in enumerate(rank):
            if p['score']!=prior:points=max(1,len(rank)-i);prior=p['score']
            t['points'][p['id']]=t['points'].get(p['id'],0)+points
        t['history'].append({'mode':r['mode'],'round':t['round'],'scores':{p['id']:p['score'] for p in ps}})
        if t['round']>=t['target'] and ps:
            best=max(t['points'].get(p['id'],0) for p in ps);leaders=[p['id'] for p in ps if t['points'].get(p['id'],0)==best]
            t['ties']=leaders if len(leaders)>1 else []
            if len(leaders)==1:t['winner']=leaders[0]

def gameplayers(r):return list(r['players'].values())
def end(r,msg='Round finished!'):
    r['phase']='results';r['message']=msg;r['until']=0
def reset_positions(r):
    for i,p in enumerate(gameplayers(r)):
        p.update(x=100+(i%4)*235,y=150+(i//4)*240,score=0,alive=True,carry=None,dx=0,dy=0,action=False,last_input=0,vx=0,vy=0,g=1,finished=False,clues=0,evidence=[],strokes=0,dash_until=0,dash_ready=0,cursor_x=W/2,cursor_y=H/2,cursor_visible=False)
CORE_MAPS={'color':('classic','islands','checker'),'kitchen':('classic','market','island'),'golf':('classic','zigzag','garden','crossing'),'gravity':('classic','tunnel','switchback')}
def select_map(mode,conf):
    opts=CORE_MAPS.get(mode,('classic',));m=conf.get('map','classic')
    return random.choice(opts) if m=='random' else m if m in opts else 'classic'
def apply_core_map(r,mode,conf):
    d=r['data'];name=select_map(mode,conf);d['map']=name
    if mode=='color':
        if name=='islands':d['blocked']=[y*18+x for y in range(2,10) for x in range(3,15) if (x in (5,12) and y not in (4,7)) or (y in (4,7) and x in (7,8,9,10))]
        elif name=='checker':d['blocked']=[y*18+x for y in (2,5,8) for x in (3,7,11,15)]
        else:d['blocked']=[]
    elif mode=='kitchen':
        if name=='market':
            for f,(x,y) in zip(d['items'],[(100,270),(350,90),(860,270),(610,450)]):f.update(x=x,y=y)
        elif name=='island':
            for f,(x,y) in zip(d['items'],[(220,110),(740,110),(220,430),(740,430)]):f.update(x=x,y=y)
    elif mode=='golf':
        if name=='zigzag':d.update(hole=point(875,110),walls=[dict(x=245,y=0,w=34,h=318),dict(x=478,y=225,w=38,h=315),dict(x=705,y=0,w=34,h=255)],par=7)
        elif name=='garden':d.update(hole=point(850,407),walls=[dict(x=250,y=115,w=130,h=35),dict(x=435,y=180,w=38,h=210),dict(x=600,y=75,w=122,h=35),dict(x=640,y=415,w=40,h=125)],par=6)
        elif name=='crossing':d.update(hole=point(858,270),walls=[dict(x=310,y=160,w=34,h=220),dict(x=520,y=0,w=35,h=170),dict(x=520,y=370,w=35,h=170),dict(x=730,y=160,w=35,h=220)],par=6)
    elif mode=='gravity':
        if name=='tunnel':d['obstacles']=[dict(x=170+i*145,y=0 if i%2 else 340,w=40,h=200) for i in range(5)]
        elif name=='switchback':d['obstacles']=[dict(x=160+i*108,y=0 if i%2 else 365,w=24,h=175) for i in range(7)]
def start(r,mode):
    r.update(mode=mode,phase='playing',until=now()+MODES[mode][1],message='',data={},started=now(),scored=False,team_result=None,round_id=secrets.token_hex(4))
    r['mvp']=[];r['votes']={}
    assign_teams(r)
    if r.get('format')=='tournament':
        if not r.get('tournament'):new_tournament(r)
        r['tournament']['round']+=1
    reset_positions(r);d=r['data'];ps=gameplayers(r)
    conf=r.get('game_config',{}).get(mode,{})
    if mode not in ('tag','party') and isinstance(conf.get('duration'),int) and conf['duration']>0:r['until']=now()+max(20,min(180,conf['duration']))
    if mode in EXTRA:EXTRA[mode].start(r);return
    if mode=='color': d['tiles']=[None]*216;d['splashes']=[];apply_core_map(r,mode,conf)
    elif mode=='kitchen':
        d.update(items=[point(90,90,kind='tomato'),point(870,90,kind='cheese'),point(90,450,kind='lettuce'),point(870,450,kind='bread')],recipe=random.choices(FOODS,k=3),progress=0,delivered=0,combo=0,best_combo=0,order_flash=0);apply_core_map(r,mode,conf)
    elif mode=='golf':
        d.update(hole=point(855,270),walls=[dict(x=310,y=0,w=36,h=210),dict(x=560,y=325,w=36,h=215)],par=5);apply_core_map(r,mode,conf)
        for i,p in enumerate(ps):p.update(x=75,y=70+50*i)
    elif mode=='party':
        d.update(stage=0,stage_until=now()+20,coins=[],memory=[],step=0,falling=[],hazards=[]);party_stage(r,0)
    elif mode=='mystery':
        d.update(saboteur=random.choice(ps)['id'],clues=[point(random.randint(80,880),random.randint(70,470),id=i) for i in range(12)],votes={},voting=False,required=8,collected=0)
    elif mode=='draw':
        drawer=random.choice([p for p in ps if p['id']!=r.get('last_drawer')] or ps)['id'];r['last_drawer']=drawer;d.update(drawer=drawer,word=random.choice(WORDS),lines=[],guesses=[],guessed=[])
    elif mode=='gravity':
        d.update(obstacles=[dict(x=i*126+190,y=0 if i%2 else 355,w=32,h=185) for i in range(6)],finish=900);apply_core_map(r,mode,conf)
        for i,p in enumerate(ps):p.update(x=45,y=480-i*5)
    elif mode=='tag':platformer.start_tag(r,now())
def party_stage(r,stage):
    d=r['data'];d.update(stage=stage,stage_until=now()+20)
    for i,p in enumerate(gameplayers(r)):
        p.update(x=80+i*105,y=480,alive=True,finished=False,dx=0,dy=0,memory_index=0)
    if stage==0:platformer.start_race(r,now())
    if stage==1:d['events']=[];d['platforms']=[];d['falling']=[dict(x=x*120,y=y*108,w=120,h=108,open=False) for y in range(5) for x in range(8)]
    if stage==2:d['memory']=[random.randrange(4) for _ in range(5)];d['show_until']=now()+4
def tick(r,dt,t):
    if r['phase']!='playing':return
    ps=gameplayers(r);d=r['data'];mode=r['mode']
    if len(ps)<MODES[mode][2]:end(r,'Not enough players left.');return
    if t>=r['until']:
        if mode=='mystery':resolve_mystery(r)
        elif mode in EXTRA and hasattr(EXTRA[mode],'timeout'):EXTRA[mode].timeout(r)
        else:end(r)
        return
    for p in ps:
        if p.get('bot'):
            if t>=p.get('bot_next',0) and hasattr(EXTRA.get(mode),'bot_step'):
                p['bot_next']=t+{'easy':.34,'normal':.18,'hard':.10}.get(r.get('bot_level'),.18);p['last_input']=t;EXTRA[mode].bot_step(r,p,t)
            elif not hasattr(EXTRA.get(mode),'bot_step'):v7_room.bot_tick(r,p,t,action)
        if t-p['last_input']>0.65:p['dx']=p['dy']=0
    if mode in EXTRA:EXTRA[mode].tick(r,dt,t);return
    if mode=='tag':platformer.tick_tag(r,dt,t);return
    if mode=='party' and d['stage']==0:
        platformer.tick_race(r,dt,t)
        if t>=d['stage_until'] or all(p['finished'] for p in ps):party_stage(r,1)
        return
    for p in ps:
        if not p['alive'] or p['finished'] or mode=='draw':continue
        if mode=='golf':
            nx=p['x']+p['vx']*dt;ny=p['y']+p['vy']*dt
            if nx<15 or nx>W-15:p['vx']*=-.68;nx=clamp(nx,15,W-15)
            if ny<15 or ny>H-15:p['vy']*=-.68;ny=clamp(ny,15,H-15)
            for b in d['walls']:
                if b['x']-10<nx<b['x']+b['w']+10 and b['y']-10<ny<b['y']+b['h']+10:
                    if not(b['x']-10<p['x']<b['x']+b['w']+10):p['vx']*=-.7;nx=p['x']
                    else:p['vy']*=-.7;ny=p['y']
            p.update(x=nx,y=ny,vx=p['vx']*.95**(dt*20),vy=p['vy']*.95**(dt*20))
            if dist(p,d['hole'])<22 and math.hypot(p['vx'],p['vy'])<180:
                p['finished']=True;p['score']=max(1,20-p['strokes'])
            continue
        if mode=='gravity':
            old=p['x'];p['x']=clamp(p['x']+p['dx']*215*dt,18,W-18)
            p['vy']=clamp(p['vy']+p['g']*750*dt,-430,430)
            p['y']=clamp(p['y']+p['vy']*dt,18,H-18)
            if p['y'] in (18,H-18):p['vy']=0
            if any(b['x']-13<p['x']<b['x']+b['w']+13 and b['y']-13<p['y']<b['y']+b['h']+13 for b in d['obstacles']):p['x']=max(18,old-8);p['vy']=0
            if p['x']>=d['finish']:p['finished']=True;p['score']=100+int(r['until']-t)
            else:p['score']=max(p['score'],int(p['x']/10))
            continue
        speed=190
        p['x']=clamp(p['x']+p['dx']*speed*dt,17,W-17);p['y']=clamp(p['y']+p['dy']*speed*dt,17,H-17)
        if mode=='color':
            i=min(11,int(p['y']/45))*18+min(17,int(p['x']/ (W/18)))
            if i not in d.get('blocked',[]):d['tiles'][i]=p['id']
        elif mode=='kitchen':
            if p['carry'] is None:
                for food in d['items']:
                    if dist(p,food)<33:p['carry']=food['kind']
            if p['carry'] and dist(p,point(480,270))<48:
                if p['carry']==d['recipe'][d['progress']]:
                    d['progress']+=1;d['combo']=min(9,d['combo']+1);d['best_combo']=max(d['combo'],d['best_combo']);p['score']+=1
                    if d['progress']==3:
                        p['score']+=2+min(3,d['combo']//3);d.update(recipe=random.choices(FOODS,k=3),progress=0,delivered=d['delivered']+1,order_flash=t+1.2)
                else:d['combo']=0
                p['carry']=None
        elif mode=='party':
            stage=d['stage']
            if stage==0:
                for b in d['hazards']:
                    if b['x']-12<p['x']<b['x']+b['w']+12 and b['y']-12<p['y']<b['y']+b['h']+12:p['y']=480
                if p['y']<48:p['score']+=3;p['finished']=True
            if stage==1:
                for b in d['falling']:
                    if b['open'] and b['x']<p['x']<b['x']+b['w'] and b['y']<p['y']<b['y']+b['h']:p['alive']=False
        elif mode=='mystery' and not d['voting']:
            for c in d['clues'][:]:
                if dist(p,c)<27:
                    d['clues'].remove(c)
                    if p['id']!=d['saboteur']:
                        p['clues']+=1;d['collected']+=1
                        options=[q['name'] for q in ps if q['id'] not in (d['saboteur'],p['id']) and q['name'] not in p['evidence']]
                        if options:p['evidence'].append(random.choice(options))
            if d['collected']>=d['required'] or not d['clues'] or r['until']-t<20:d['voting']=True
    if mode=='color':
        d['splashes']=[v for v in d.get('splashes',[]) if t-v['time']<.85]
        for p in ps:p['score']=d['tiles'].count(p['id'])
    if mode in ('golf','gravity') and all(p['finished'] for p in ps):end(r)
    if mode=='party':
        if d['stage']==1 and int((t-r['started'])*2)%3==0 and t-d.get('fall_last',0)>1.1:
            choices=[b for b in d['falling'] if not b['open']]
            if choices:random.choice(choices)['open']=True;d['fall_last']=t
        if t>=d['stage_until']:
            if d['stage']==1:
                for p in ps:
                    if p['alive']:p['score']+=3
            if d['stage']<2:party_stage(r,d['stage']+1)
            else:end(r)
    if mode=='mystery':
        if r['until']-t<20:d['voting']=True
        if d['voting'] and len(d['votes'])>=len(ps):resolve_mystery(r)
def resolve_mystery(r):
    d=r['data'];v=list(d['votes'].values());suspect=max(set(v),key=v.count) if v else None
    correct=suspect==d['saboteur'] and v.count(suspect)>len(r['players'])/2
    for p in gameplayers(r):p['score']=10 if (p['id']!=d['saboteur'])==correct else 0
    end(r,'Detectives caught the saboteur!' if correct else 'The saboteur escaped!')
def snapshot(r,p):
    t=now()
    d=deepcopy(r['data'])
    if r['mode']=='color':
        for event in d.get('splashes',[]):event['age']=t-event.pop('time')
    if r['mode'] in ('tag','party'):
        for event in d.get('events',[]):event['age']=t-event.pop('time')
    if r['mode']=='mystery' and r['phase']=='playing':
        saboteur=d.pop('saboteur');d['role']='Audience' if p.get('display') else ('Saboteur' if saboteur==p['id'] else 'Detective');d['voted']=p['id'] in d.pop('votes');d['evidence']=list(p.get('evidence',[])) if d['role']=='Detective' else []
    if r['mode']=='draw' and r['phase']=='playing' and d['drawer']!=p['id']:d['word']=''
    if r['mode']=='party' and d.get('stage')==2:
        d['memory_progress']=p.get('memory_index',0)
        if t>d.get('show_until',0):d['memory']=[]
    for key in ('boom','stage_until','show_until','order_flash'):
        if key in d:d[key]=max(0,round(d[key]-t,2))
    players=[{k:v for k,v in q.items() if k not in ('token','last','last_input','dx','dy','action','memory_index','input_seq','evidence','bot_target','bot_target_until','bot_next','last_chat')} for q in gameplayers(r)]
    if r['mode']=='mystery' and r['phase']=='playing':
        for q in players:q.pop('clues',None)
    for q in players:
        q['dash']=max(0,round(q.pop('dash_until',0)-t,2));q['dash_cooldown']=max(0,round(q.pop('dash_ready',0)-t,2));q['speed_boost']=max(0,round(q.pop('speed_until',0)-t,2))
    if d and r['phase']!='lobby' and r['mode'] in EXTRA and hasattr(EXTRA[r['mode']],'public'):d=EXTRA[r['mode']].public(r,p,d)
    controller=r.get('layout')=='shared' and not p.get('display')
    if controller:
        # Controller-only clients never need board geometry, sprites, chess positions or ink.
        allowed={'holder','boom','countdown','round','last_event','recipe','progress','delivered','combo','best_combo','order_flash','stage','stage_until','show_until','memory_progress','voting','role','voted','evidence','collected','required','saboteur','drawer','word','guessed','turn','moving','notice','side','white','black','check','selected','goals','lastTeam','pause','order','lap','laps','gate','lockTime','sparkTime','winningTeam','team'}
        allowed.update(getattr(EXTRA.get(r['mode']),'CONTROLLER_KEYS',()))
        allowed.update({'trivia_round','trivia_total','question','options','answered','reveal','correct','explanation','turn_remaining','relay_round','relay_total','pulses','pulse_remaining','event','safe_remaining','timer','ready','remaining','target','next_stop','found','hiding','own_prop','tagger','delivery_target','goalLimit','map','beat','round_remaining','answer_locked','answered_count','flag_mode','pulse_index','pulse_attempted','pulse_feedback','pulse_results','goal_limit','serve','own_prop','map_title','transfer_count','powerups'})
        d={k:v for k,v in d.items() if k in allowed}
    return dict(code=r['code'],host=r['host'],phase=r['phase'],mode=r['mode'],round_id=r.get('round_id',''),seconds=max(0,round(r['until']-t,1)),players=players,you=p['id'],data=d,message=r['message'],display=p.get('display',False),controller=controller,layout=r.get('layout','devices'),format=r.get('format','casual'),round_count=r.get('round_count',3),team_result=deepcopy(r.get('team_result')),tournament=deepcopy(r.get('tournament')),catalog=MODES,profile=p.get('avatar','robot'),spectator=p.get('spectator',False),chat=r.get('chat',[]),votes=r.get('votes',{}),mvp=r.get('mvp',[]),game_config=r.get('game_config',{}),ready_required=r.get('ready_required',False),team_shuffle=r.get('team_shuffle',False),bot_level=r.get('bot_level','normal'))
def loop():
    last=now()
    while True:
        t=now()
        with lock:
            for key,r in list(rooms.items()):
                for pid,p in list(r.get('spectators',{}).items()):
                    if t-p['last']>180:del r['spectators'][pid]
                for pid,p in list(r['players'].items()):
                    if not p.get('bot') and t-p['last']>180:del r['players'][pid]
                if r.get('display') and t-r['display']['last']>180:r.update(display=None,host='',phase='results',message='Shared screen disconnected. Create a new room.',until=0,scored=True)
                if not any(not p.get('bot') for p in r['players'].values()) and not r.get('display'):del rooms[key];continue
                if r.get('layout')!='shared' and r['host'] not in r['players']:r['host']=next((p['id'] for p in gameplayers(r) if not p.get('bot')),next(iter(r['players']),'') )
                tick(r,min(.1,t-last),t)
                finalize(r)
        last=t;time.sleep(.0333)
def action(r,p,a):
    mode=r['mode'];d=r['data']
    if r['phase']!='playing' or not p['alive'] or p['finished'] or p.get('display'):return
    if mode in EXTRA:EXTRA[mode].action(r,p,a,now());return
    if mode=='tag' or (mode=='party' and d['stage']==0):platformer.action(r,p,a,now());return
    if mode=='color' and now()>=p.get('dash_ready',0):
        p['dash_ready']=now()+5;tx=min(17,int(p['x']/(W/18)));ty=min(11,int(p['y']/45))
        for y in range(max(0,ty-1),min(12,ty+2)):
            for x in range(max(0,tx-1),min(18,tx+2)):
                if y*18+x not in d.get('blocked',[]):d['tiles'][y*18+x]=p['id']
        d['splashes'].append({'x':p['x'],'y':p['y'],'color':p['color'],'time':now()})
    elif mode=='gravity':p['g']*=-1;p['vy']=0
    elif mode=='kitchen':p['carry']=None
    elif mode=='golf' and math.hypot(p['vx'],p['vy'])<20:
        x=clamp(float(a.get('x',p['x']+200)),0,W);y=clamp(float(a.get('y',p['y'])),0,H)
        dx=x-p['x'];dy=y-p['y'];length=math.hypot(dx,dy)
        if length>8:p.update(vx=dx/length*clamp(length*2.7,90,720),vy=dy/length*clamp(length*2.7,90,720),strokes=p['strokes']+1)
    elif mode=='party' and d['stage']==2 and now()>d['show_until']:
        i=p['memory_index']
        if i<5 and a.get('button')==d['memory'][i]:
            p['memory_index']+=1
            if p['memory_index']==5:p['finished']=True;p['score']+=5
        else:p['memory_index']=0
    elif mode=='mystery' and d['voting'] and a.get('vote') in r['players'] and p['id'] not in d['votes']:d['votes'][p['id']]=a['vote']
    elif mode=='draw':
        if p['id']==d['drawer']:
            if a.get('clear'):d['lines']=[]
            elif len(d['lines'])<2000:
                pts=a.get('line')
                if isinstance(pts,list) and len(pts) in (4,6) and all(isinstance(x,(float,int)) and math.isfinite(x) for x in pts[:4]):
                    palette=['#243349','#ef6262','#f3bd31','#3aab7d','#397fe8','#9b60e5','#ffffff']
                    color=pts[4] if len(pts)==6 and pts[4] in palette else palette[0]
                    width=pts[5] if len(pts)==6 and pts[5] in (3,6,12,20) else 6
                    d['lines'].append([clamp(x,0,W if i%2==0 else H) for i,x in enumerate(pts[:4])]+[color,width])
        elif p['id'] not in d['guessed']:
            guess=str(a.get('guess','')).strip()[:60]
            if guess:
                if guess.casefold()==d['word'].casefold():
                    d['guessed'].append(p['id']);p['score']+=5;r['players'][d['drawer']]['score']+=2;d['guesses'].append({'name':p['name'],'text':'guessed correctly!'})
                    if len(d['guessed'])==len(r['players'])-1:end(r,'Everyone guessed!')
                else:d['guesses'].append({'name':p['name'],'text':guess})
                d['guesses']=d['guesses'][-12:]
class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*args):pass
    def sendjson(self,val,status=200):
        b=json.dumps(val,separators=(',',':')).encode();compressed=len(b)>1024 and 'gzip' in self.headers.get('Accept-Encoding','').lower()
        if compressed:b=gzip.compress(b,compresslevel=3)
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Vary','Accept-Encoding')
        if compressed:self.send_header('Content-Encoding','gzip')
        self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/state':
            q=parse_qs(u.query)
            with lock:
                r=rooms.get(q.get('code',[''])[0]);p=auth(r,self.headers.get('X-Party-Token',''))
                if p:
                    p['last']=now();finalize(r);data=snapshot(r,p)
                    if r['phase']!='lobby':data.pop('catalog',None)
                    if q.get('view',[''])[0]=='tv':
                        for field in ('chat','votes'):data.pop(field,None)
                        if r['phase']!='lobby':data.pop('game_config',None)
                else:data=None
            if data is None:return self.sendjson({'error':'Room or session expired'},404)
            host=self.headers.get('Host','').split(':')[0].lower()
            if host in ('localhost','127.0.0.1'):
                data['lan_urls']=[f'http://{ip}:{self.server.server_port}' for ip in lan_ips()]
            return self.sendjson(data)
        if u.path=='/api/qr':
            q=parse_qs(u.query);url=q.get('url',[''])[0];parsed=urlparse(url)
            if len(url)>256 or parsed.scheme not in ('http','https') or not parsed.hostname or not parsed.query.startswith('room='):
                self.send_error(400);return
            qr=QRCode(None,QRErrorCorrectLevel.M);qr.addData(url);qr.make();n=qr.getModuleCount()
            path=''.join(f'M{x+4},{y+4}h1v1h-1z' for y in range(n) for x in range(n) if qr.isDark(y,x))
            b=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n+8} {n+8}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path fill="#101827" d="{path}"/></svg>'.encode()
            self.send_response(200);self.send_header('Content-Type','image/svg+xml');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if u.path=='/api/catalog':return self.sendjson(MODES)
        if u.path=='/health':return self.sendjson({'ok':True})
        name={'/tv':'tv.html','/tv/':'tv.html','/tv.js':'tv.js','/tv.css':'tv.css','/':'index.html','/app.js':'app.js','/art.js':'art.js','/style.css':'style.css','/extra_drive.js':'extra_drive.js','/extra_table.js':'extra_table.js','/extra_party.js':'extra_party.js','/platform_art.js':'platform_art.js'}.get(u.path)
        if not name and u.path in ('/v7_party.js','/v7_table.js','/v7_sports.js','/v7_ui.js','/v8_table.js','/v8_stack.js','/v8_bump.js','/manifest.webmanifest','/sw.js','/icon.svg','/icon-192.png','/icon-512.png'):name=u.path[1:]
        if not name and u.path.startswith('/thumb-') and u.path[7:-4] in MODES and u.path.endswith('.png'):name=u.path[1:]
        if not name or not (ROOT/name).is_file():self.send_error(404);return
        b=(ROOT/name).read_bytes();self.send_response(200);self.send_header('Content-Type','application/javascript' if name.endswith('.js') else {'index.html':'text/html; charset=utf-8','tv.html':'text/html; charset=utf-8','tv.css':'text/css','style.css':'text/css','manifest.webmanifest':'application/manifest+json','icon.svg':'image/svg+xml'}.get(name,'image/png'));self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        if self.path!='/api':self.send_error(404);return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if n>16000 or n<0:raise ValueError()
            a=json.loads(self.rfile.read(n))
            with lock:
                result=self.api(a)
            self.sendjson(result)
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:self.sendjson({'error':str(e) or 'Bad request'},400)
    def api(self,a):
        op=a['op'];roomcode=str(a.get('code','')).upper()
        if op in ('create','join','spectate'):
            name=str(a.get('name','')).strip()[:20]
            if not name:raise ValueError('Enter your nickname')
            avatar=a.get('avatar','robot')
            if avatar not in AVATARS:avatar='robot'
            if op=='create':
                if len(rooms)>=200:raise ValueError('Server full')
                roomcode=code()
                while roomcode in rooms:roomcode=code()
                layout='shared' if a.get('layout')=='shared' else 'devices'
                rooms[roomcode]=dict(code=roomcode,host='',phase='lobby',players={},display=None,layout=layout,mode='tag',format='casual',round_count=3,tournament=None,team_result=None,data={},until=0,message='')
            r=rooms.get(roomcode)
            if op=='create':
                v7_room.init(r);r['password']=str(a.get('password',''))[:32]
            if not r:raise ValueError('Room code not found')
            if op in ('join','spectate') and r.get('password') and not secrets.compare_digest(r['password'].encode(),str(a.get('password','')).encode()):raise ValueError('Room password required or incorrect')
            if op=='spectate':
                viewers=r.setdefault('spectators',{})
                if len(viewers)>=8:raise ValueError('Spectator seats full')
                p=player(name,'#ffffff',avatar,True);p['spectator']=True;viewers[p['id']]=p
                return dict(code=roomcode,token=p['token'],id=p['id'],display=True,spectator=True,controller=False,layout=r['layout'])
            if r['phase']!='lobby':raise ValueError('Round already started; wait for lobby')
            if len(r['players'])>=8:raise ValueError('Room is full')
            if op=='create' and r['layout']=='shared':
                p=player(name,'#ffffff',avatar,True);r['display']=p;r['host']=p['id']
            else:
                color=next(c for c in COLORS if c not in [q['color'] for q in r['players'].values()])
                p=player(name,color,avatar);p['ready']=True;r['players'][p['id']]=p
                if not r['host']:r['host']=p['id']
                assign_teams(r)
                if r.get('tournament'):r['tournament']=None
            return dict(code=roomcode,token=p['token'],id=p['id'],display=p.get('display',False),controller=r['layout']=='shared' and not p.get('display'),layout=r['layout'])
        r=rooms.get(roomcode)
        if not r:raise ValueError('Room expired')
        p=auth(r,str(a.get('token','')))
        if not p:raise ValueError('Invalid session')
        p['last']=now()
        if op=='leave':
            if p.get('spectator'):r.get('spectators',{}).pop(p['id'],None)
            elif p.get('display'):
                r.update(display=None,host='',phase='results',message='Shared screen disconnected. Create a new room.',until=0,scored=True)
            else:del r['players'][p['id']]
        elif op=='chat':
            v7_room.add_chat(r,p,a,now())
        elif op=='ready' and not p.get('display'):
            p['ready']=bool(a.get('ready',True))
        elif op=='vote_game':
            if a.get('mode') in MODES:r.setdefault('votes',{})[p['id']]=a['mode']
        elif op=='room_settings':
            if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host lobby only')
            v7_room.settings(r,a)
        elif op=='add_bot':
            if r['host']!=p['id'] or r['phase']!='lobby' or len(r['players'])>=8:raise ValueError('Host lobby only, maximum 8')
            c=next(c for c in COLORS if c not in [q['color'] for q in gameplayers(r)])
            q=player('Bot '+str(len([q for q in gameplayers(r) if q.get('bot')])+1),c,'robot');q.update(bot=True,ready=True);r['players'][q['id']]=q
            assign_teams(r)
        elif op in ('kick','transfer'):
            if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host lobby only')
            target=r['players'].get(str(a.get('player','')))
            if not target or target['id']==r['host']:raise ValueError('Invalid player')
            if op=='kick':del r['players'][target['id']]
            elif not p.get('display') and not target.get('bot'):r['host']=target['id']
            else:raise ValueError('Cannot transfer TV display or bot')
        elif op=='configure':
            if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host only')
            kind=a.get('format','casual')
            if kind not in ('casual','teams','tournament'):raise ValueError('Unknown format')
            r.update(format=kind,round_count=max(3,min(10,int(a.get('round_count',3)))),tournament=None)
        elif op=='start':
            if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host only')
            mode=a['mode']
            if r.get('ready_required') and not all(q.get('ready',True) for q in gameplayers(r)):raise ValueError('Waiting for players to ready up')
            if mode=='random':
                options=[m for m in MODES if can_play(r,m)]
                if not options:raise ValueError('No compatible games')
                mode=random.choice(options)
            if not can_play(r,mode):raise ValueError('Choose a game compatible with your player count and format')
            if r.get('format')=='tournament':new_tournament(r)
            start(r,mode)
        elif op=='next':
            if r['host']!=p['id'] or r['phase']!='results' or r.get('format')!='tournament':raise ValueError('Host only')
            finalize(r)
            if r['tournament'].get('winner'):raise ValueError('Tournament finished')
            start(r,next_tournament_mode(r))
        elif op=='restart':
            if r['host']!=p['id'] or r['phase']!='results':raise ValueError('Host only')
            if not can_play(r,r['mode']):raise ValueError('Not enough players for rematch')
            if r.get('format')=='tournament':new_tournament(r)
            start(r,r['mode'])
        elif op=='lobby':
            if r['host']!=p['id']:raise ValueError('Host only')
            r.update(phase='lobby',data={},until=0,message='',tournament=None,team_result=None)
        elif op=='input' and not p.get('display'):
            dx=float(a.get('dx',0));dy=float(a.get('dy',0))
            if not math.isfinite(dx) or not math.isfinite(dy):raise ValueError('Invalid movement')
            seq=a.get('seq')
            if isinstance(seq,int):
                if seq<=p.get('input_seq',-1):return {'ok':True}
                p['input_seq']=seq
            length=max(1,math.hypot(dx,dy));p.update(dx=dx/length,dy=dy/length,last_input=now())
        elif op=='cursor':
            if r.get('layout')!='shared' or r['phase']!='playing' or p.get('display'):raise ValueError('Controller only')
            if MODES[r['mode']][5]!='tap' and not (MODES[r['mode']][5]=='draw' and r['data']['drawer']==p['id']):return {'ok':True}
            x,y=float(a.get('x',W/2)),float(a.get('y',H/2))
            if not math.isfinite(x) or not math.isfinite(y):raise ValueError('Invalid cursor')
            p.update(cursor_x=clamp(x,0,W),cursor_y=clamp(y,0,H),cursor_visible=True)
        elif op=='action':
            if r.get('layout')=='shared' and not p.get('display') and MODES[r['mode']][5]=='tap' and 'x' in a and 'y' in a:
                x,y=float(a['x']),float(a['y'])
                if not math.isfinite(x) or not math.isfinite(y):raise ValueError('Invalid tap')
                p.update(cursor_x=clamp(x,0,W),cursor_y=clamp(y,0,H),cursor_visible=True)
            action(r,p,a)
        elif op=='draw_batch':
            if MODES[r['mode']][5]=='draw' and r['phase']=='playing' and r['data'].get('drawer')==p['id']:
                segments=a.get('segments',[])
                if isinstance(segments,list):
                    for segment in segments[:32]:action(r,p,{'line':segment})

        return {'ok':True}
if __name__=='__main__':
    threading.Thread(target=loop,daemon=True).start()
    port=int(os.environ.get('PORT','8765'));server=ThreadingHTTPServer(('0.0.0.0',port),Handler)
    print(f'PartyGrid is running! PC: http://localhost:{port}',flush=True)
    try:
        for ip in lan_ips():
            print(f'Same Wi-Fi: http://{ip}:{port}',flush=True)
    except OSError:pass
    server.serve_forever()
