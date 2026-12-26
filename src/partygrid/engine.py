"""Transport-independent authoritative state machine for PartyGrid."""
import math,random,secrets,re
from copy import deepcopy
from .common import W,H,now,clamp,dist,point,gameplayers,end
from .registry import REGISTRY
from . import room_features as v7_room
from . import content_packs
from .games import platformer
from .games.classic import FOODS,WORDS,CORE_MAPS,party_stage,resolve_mystery
MODES=REGISTRY.modes
PACK_CATALOG=content_packs.pack_catalog()
# Compatibility alias for old tests/extensions; all new dispatch uses REGISTRY.
EXTRA={k:v for k,v in REGISTRY.plugins.items() if v.__name__.split('.')[-1]!='classic'}
AVATARS=['robot','cat','frog','fox','panda','alien','ninja','ghost','bear','dog','owl','rabbit','unicorn','octopus','tiger','penguin','star','crown','dragon','wizard']
DEFAULT_NAMES=['Electric','Sunset']

COLORS=['#5ce7f0','#ff756f','#a8f070','#ffce65','#ad96ff','#ff86ca','#70aaff','#f4f8ff']
rooms={}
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

def reset_positions(r):
    for i,p in enumerate(gameplayers(r)):
        p.update(x=100+(i%4)*235,y=150+(i//4)*240,score=0,alive=True,carry=None,dx=0,dy=0,action=False,last_input=0,vx=0,vy=0,g=1,finished=False,clues=0,evidence=[],strokes=0,dash_until=0,dash_ready=0,cursor_x=W/2,cursor_y=H/2,cursor_visible=False)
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
    REGISTRY[mode].start(r)
def tick(r,dt,t):
    if r['phase']!='playing':return
    ps=gameplayers(r);d=r['data'];mode=r['mode']
    if len(ps)<MODES[mode][2]:end(r,'Not enough players left.');return
    if t>=r['until']:
        plugin=REGISTRY[mode]
        if hasattr(plugin,'timeout'):plugin.timeout(r)
        else:end(r)
        return
    for p in ps:
        if p.get('bot'):
            if t>=p.get('bot_next',0) and hasattr(REGISTRY[mode],'bot_step'):
                p['bot_next']=t+{'easy':.34,'normal':.18,'hard':.10}.get(r.get('bot_level'),.18);p['last_input']=t;REGISTRY[mode].bot_step(r,p,t)
            elif not hasattr(REGISTRY[mode],'bot_step'):v7_room.bot_tick(r,p,t,action)
        if t-p['last_input']>0.65:p['dx']=p['dy']=0
    REGISTRY[mode].tick(r,dt,t)
def snapshot(r,p):
    t=now()
    d=deepcopy(r['data'])
    players=[{k:v for k,v in q.items() if k not in ('token','last','last_input','dx','dy','action','memory_index','input_seq','evidence','bot_target','bot_target_until','bot_next','last_chat','last_cheer','profile_id')} for q in gameplayers(r)]
    plugin=REGISTRY.plugins.get(r['mode'])
    if plugin and hasattr(plugin,'public_players'):players=plugin.public_players(r,players)
    for q in players:
        q['dash']=max(0,round(q.pop('dash_until',0)-t,2));q['dash_cooldown']=max(0,round(q.pop('dash_ready',0)-t,2));q['speed_boost']=max(0,round(q.pop('speed_until',0)-t,2))
    if d and r['phase']!='lobby' and plugin and hasattr(plugin,'public'):d=plugin.public(r,p,d)
    controller=r.get('layout')=='shared' and not p.get('display')
    if controller:
        # Controller-only clients never need board geometry, sprites, chess positions or ink.
        allowed={'holder','boom','countdown','round','last_event','recipe','progress','delivered','combo','best_combo','order_flash','stage','stage_until','show_until','memory_progress','voting','role','voted','evidence','collected','required','saboteur','drawer','word','guessed','turn','moving','notice','side','white','black','check','selected','goals','lastTeam','pause','order','lap','laps','gate','lockTime','sparkTime','winningTeam','team'}
        allowed.update(getattr(plugin,'CONTROLLER_KEYS',()))
        allowed.update({'trivia_round','trivia_total','question','options','answered','reveal','correct','explanation','turn_remaining','relay_round','relay_total','pulses','pulse_remaining','event','safe_remaining','timer','ready','remaining','target','next_stop','found','hiding','own_prop','tagger','delivery_target','goalLimit','map','beat','round_remaining','answer_locked','answered_count','flag_mode','pulse_index','pulse_attempted','pulse_feedback','pulse_results','goal_limit','serve','own_prop','map_title','transfer_count','powerups','case_title','case_brief','pack_name','afk_remaining'})
        d={k:v for k,v in d.items() if k in allowed}
    return dict(code=r['code'],host=r['host'],phase=r['phase'],mode=r['mode'],round_id=r.get('round_id',''),seconds=max(0,round(r['until']-t,1)),players=players,you=p['id'],data=d,message=r['message'],display=p.get('display',False),controller=controller,layout=r.get('layout','devices'),format=r.get('format','casual'),round_count=r.get('round_count',3),team_result=deepcopy(r.get('team_result')),tournament=deepcopy(r.get('tournament')),catalog=MODES,profile=p.get('avatar','robot'),spectator=p.get('spectator',False),chat=r.get('chat',[]),votes=r.get('votes',{}),mvp=r.get('mvp',[]),game_config=r.get('game_config',{}),ready_required=r.get('ready_required',False),team_shuffle=r.get('team_shuffle',False),bot_level=r.get('bot_level','normal'),locked=r.get('locked',False),muted=r.get('muted',[]),cheers=r.get('cheers',[]),afk_skip=r.get('afk_skip',False),pack_summary=content_packs.pack_summary(r,r['mode']) if r['mode'] in ('trivia','relay','draw','mystery') else None,pack_catalog=PACK_CATALOG if r['phase']=='lobby' else None,spectators=[{'id':q['id'],'name':q['name'],'avatar':q.get('avatar','robot')} for q in r.get('spectators',{}).values()])

def advance(dt,t=None):
    t=now() if t is None else t
    for key,r in list(rooms.items()):
        for pid,p in list(r.get('spectators',{}).items()):
            if t-p['last']>180:del r['spectators'][pid]
        for pid,p in list(r['players'].items()):
            if not p.get('bot') and t-p['last']>180:del r['players'][pid]
        if r.get('display') and t-r['display']['last']>180:r.update(display=None,host='',phase='results',message='Shared screen disconnected. Create a new room.',until=0,scored=True)
        if not any(not p.get('bot') for p in r['players'].values()) and not r.get('display'):del rooms[key];continue
        if r.get('layout')!='shared' and r['host'] not in r['players']:r['host']=next((p['id'] for p in gameplayers(r) if not p.get('bot')),next(iter(r['players']),''))
        tick(r,min(.1,max(0,dt)),t);finalize(r)
def action(r,p,a):
    if r['phase']!='playing' or not p['alive'] or p['finished'] or p.get('display'):return
    REGISTRY[r['mode']].action(r,p,a,now())
def api(a):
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
        if op in ('join','spectate') and r.get('locked'):raise ValueError('This room is locked')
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
            if r.get('tournament') and not r.get('recover_pending'):r['tournament']=None
        profile=str(a.get('profile_id',''))
        if re.fullmatch(r'[A-Za-z0-9_-]{8,64}',profile):p['profile_id']=profile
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
    elif op=='cheer':
        v7_room.cheer(r,p,a,now())
    elif op=='lock_room':
        if r['host']!=p['id']:raise ValueError('Host only')
        r['locked']=bool(a.get('locked',True))
    elif op=='mute':
        if r['host']!=p['id']:raise ValueError('Host only')
        target=str(a.get('player',''))
        if target not in r['players'] and target not in r.get('spectators',{}):raise ValueError('Player not found')
        if target==r['host']:raise ValueError('Cannot mute host')
        muted=r.setdefault('muted',[])
        if bool(a.get('muted',True)) and target not in muted:muted.append(target)
        elif not bool(a.get('muted',True)) and target in muted:muted.remove(target)
    elif op=='content_pack':
        if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host lobby only')
        mode=str(a.get('mode',''))
        canonical=content_packs.validate_custom_pack(mode,a.get('pack'))
        r.setdefault('content_packs',{})[mode]=canonical
        r.setdefault('game_config',{}).setdefault(mode,{})['pack']='custom'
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
        if r['host']!=p['id'] or (op=='transfer' and r['phase']!='lobby'):raise ValueError('Host only (transfer in lobby)')
        tid=str(a.get('player',''));target=r['players'].get(tid) or r.get('spectators',{}).get(tid)
        if not target or tid==r['host']:raise ValueError('Invalid player')
        if op=='kick':
            if target.get('spectator'):r.get('spectators',{}).pop(tid,None)
            else:
                del r['players'][tid]
                if r['phase']=='playing':
                    r.update(phase='lobby',data={},until=0,message='Host removed a player. Choose the next match.',tournament=None,team_result=None,scored=True)
            if tid in r.get('muted',[]):r['muted'].remove(tid)
        elif not p.get('display') and not target.get('bot') and not target.get('spectator'):r['host']=target['id']
        else:raise ValueError('Cannot transfer TV display or bot')
    elif op=='configure':
        if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host only')
        kind=a.get('format','casual')
        if kind not in ('casual','teams','tournament'):raise ValueError('Unknown format')
        r.update(format=kind,round_count=max(3,min(10,int(a.get('round_count',3)))),tournament=None,recover_pending=False)
    elif op=='start':
        if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host only')
        mode=a['mode']
        if r.get('ready_required') and not all(q.get('ready',True) for q in gameplayers(r)):raise ValueError('Waiting for players to ready up')
        if mode=='random':
            options=[m for m in MODES if can_play(r,m)]
            if not options:raise ValueError('No compatible games')
            mode=random.choice(options)
        if not can_play(r,mode):raise ValueError('Choose a game compatible with your player count and format')
        if r.get('format')=='tournament' and not (r.pop('recover_pending',False) and r.get('tournament')):new_tournament(r)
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
        r.update(phase='lobby',data={},until=0,message='',tournament=None,team_result=None,recover_pending=False)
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
