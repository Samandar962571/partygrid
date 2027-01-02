"""Transport-independent authoritative state machine for PartyGrid."""
import math,random,secrets,re,json,logging,time
from collections import deque
from copy import deepcopy
from .common import W,H,now,clamp,dist,point,gameplayers,end
from .registry import REGISTRY
from . import room_features as v7_room
from . import content_packs
from .access import AdmissionGuard,LOBBY_IDLE_SECONDS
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
ADMISSION=AdmissionGuard()
BOT_MODES=sorted(v7_room.BOT_MODES)
SAFE_PEER_FIELDS={'id','name','avatar','color','score','alive','finished','team','bot','ready'}
_tick_samples=deque(maxlen=600)
_metric_counts={'ticks':0,'room_errors':0,'idle_lobbies_removed':0,'state_frames':0,'state_raw_bytes':0,'state_payload_bytes':0,'delta_frames':0}
def record_traffic(raw_size,payload_size,delta=False):
    _metric_counts['state_frames']+=1;_metric_counts['state_raw_bytes']+=raw_size;_metric_counts['state_payload_bytes']+=payload_size
    if delta:_metric_counts['delta_frames']+=1
def metrics():
    samples=sorted(_tick_samples);n=len(samples)
    return {**_metric_counts,'active_rooms':len(rooms),'playing_rooms':sum(r.get('phase')=='playing' for r in rooms.values()),'admission_rejected':ADMISSION.rejected,'tick_avg_ms':round(sum(samples)/n,3) if n else 0,'tick_p95_ms':round(samples[min(n-1,int(n*.95))],3) if n else 0,'tick_sample_count':n}
def code():return ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
def unique_name(r,name):
    used={p['name'].casefold() for p in list(r['players'].values())+list(r.get('spectators',{}).values())+([r['display']] if r.get('display') else [])}
    if name.casefold() not in used:return name
    for n in range(2,100):
        suffix=f' ({n})';candidate=name[:20-len(suffix)]+suffix
        if candidate.casefold() not in used:return candidate
    raise ValueError('Choose another nickname')
def player(name,color,avatar='robot',display=False):return dict(id=secrets.token_hex(4),token=secrets.token_urlsafe(24),name=name,color=color,x=0,y=0,dx=0,dy=0,last=now(),last_input=0,score=0,alive=True,carry=None,action=False,avatar=avatar,display=display,team=0)
def auth(r,token):
    if not r or not isinstance(token,str) or not token.isascii() or len(token)>128:return None
    members=list(r['players'].values())+list(r.get('spectators',{}).values())+([r['display']] if r.get('display') else [])
    return next((p for p in members if secrets.compare_digest(p['token'],token)),None)
def can_play(r,mode,count=None):
    if not isinstance(mode,str) or mode not in MODES:return False
    if any(p.get('bot') for p in r['players'].values()) and mode not in v7_room.BOT_MODES:return False
    meta=MODES[mode];n=len(r['players']) if count is None else count
    return meta[2]<=n<=meta[3] and (r.get('format')!='teams' or (meta[6] and n%2==0))
def queued_players(r):
    return [p for p in r.get('spectators',{}).values() if p.get('queued')]
def promote_queue(r,mode=None):
    """Promote in join order only at a boundary, preserving the session token."""
    waiting=[p for p in queued_players(r) if now()-p.get('last',0)<=180]
    cap=min(len(waiting),max(0,8-len(r['players'])))
    if mode is not None:
        cap=next((n for n in range(cap,-1,-1) if can_play(r,mode,len(r['players'])+n)),0)
    for p in waiting[:cap]:
        r['spectators'].pop(p['id'],None)
        color=next(c for c in COLORS if c not in [q['color'] for q in gameplayers(r)])
        p.update(color=color,display=False,spectator=False,queued=False,ready=True,x=0,y=0,dx=0,dy=0)
        r['players'][p['id']]=p
    if cap:assign_teams(r)
    return cap
def assign_teams(r):
    ps=gameplayers(r)
    if r.get('team_shuffle'):random.shuffle(ps)
    for i,p in enumerate(ps):p['team']=i%2
def series(r):return r.get('format') in ('tournament','party_night')
def new_tournament(r):
    r['tournament']={'round':0,'target':5 if r.get('format')=='party_night' else r.get('round_count',3),'points':{p['id']:0 for p in gameplayers(r)},'history':[],'winner':None,'ties':[]}
def next_tournament_mode(r):
    prior=r['tournament']['history']
    options=[m for m in MODES if can_play(r,m)]
    if not options:raise ValueError('No eligible game for this room')
    waiting=len(queued_players(r));n=len(r['players'])
    if waiting:
        def seats(m):return max((i for i in range(min(waiting,8-n)+1) if can_play(r,m,n+i)),default=0)
        best=max(seats(m) for m in options)
        options=[m for m in options if seats(m)==best]
    fresh=[m for m in options if m not in [x['mode'] for x in prior[-3:]]]
    return random.choice(fresh or options)
def night_options(r):
    """Stable, server-chosen three-game ballot for each of five rounds."""
    if r.get('format')!='party_night' or r.get('phase') not in ('lobby','results'):return []
    tournament=r.get('tournament') or {};completed=tournament.get('round',0)
    if completed>=5:return []
    options=[m for m in MODES if can_play(r,m)]
    waiting=len(queued_players(r));n=len(r['players'])
    if options and waiting:
        def seats(m):return max((i for i in range(min(waiting,8-n)+1) if can_play(r,m,n+i)),default=0)
        best=max(seats(m) for m in options)
        options=[m for m in options if seats(m)==best]
    signature=(completed,tuple(options))
    if r.get('_night_ballot_for')!=signature:
        used={a['mode'] for a in tournament.get('history',[])}
        fresh=[m for m in options if m not in used]
        old=[m for m in options if m in used]
        random.shuffle(fresh);random.shuffle(old)
        r['_night_options']=(fresh+old)[:3]
        r['_night_ballot_for']=signature
        r['votes']={id:m for id,m in r.get('votes',{}).items() if m in r['_night_options'] and id in r['players']}
    return list(r.get('_night_options',[]))
def night_selection(r):
    ballot=night_options(r)
    if not ballot:raise ValueError('No compatible Party Night games or Party Night finished')
    counts={m:sum(v==m for pid,v in r.get('votes',{}).items() if pid in r['players']) for m in ballot}
    high=max(counts.values())
    return random.choice([m for m,n in counts.items() if n==high])
def night_public(r,p):
    if r.get('format')!='party_night':return None
    t=r.get('tournament') or {};round_n=t.get('round',0);options=night_options(r);votes=r.get('votes',{})
    return {'options':options,'counts':{m:sum(v==m for pid,v in votes.items() if pid in r['players']) for m in options},
        'my_vote':votes.get(p['id']) if votes.get(p['id']) in options else None,
        'round':round_n,'target':5,'next_round':min(5,round_n+1),
        'finale':round_n==5 or (round_n==4 and r['phase']=='results'),
        'finished':round_n>=5 and r['phase']=='results'}
def score_progress(r,t,deadline):
    """Record observable score increases, not invented skill statistics."""
    for p in gameplayers(r):
        score=p.get('score',0);previous=p.get('_score_previous',score)
        if score>previous:
            p['_score_gains']=p.get('_score_gains',0)+1
            if deadline and 0<=deadline-t<=10:p['_late_score']=p.get('_late_score',0)+score-previous
        p['_score_previous']=score
def match_awards(r,players):
    if not players:return []
    high=max(p['score'] for p in players)
    def award(title,ids,detail,value):return {'title':title,'player_ids':ids,'detail':detail,'value':value}
    result=[award('Round star',[p['id'] for p in players if p['score']==high],'Highest final score',high)]
    gains=max(p.get('_score_gains',0) for p in players)
    if gains:result.append(award('Score builder',[p['id'] for p in players if p.get('_score_gains')==gains],'Most observed positive score changes',gains))
    late=max(p.get('_late_score',0) for p in players)
    if late:result.append(award('Last-second hero',[p['id'] for p in players if p.get('_late_score')==late],'Points gained in final 10 seconds',late))
    elif any(p['score']<high for p in players):
        runner=max(p['score'] for p in players if p['score']<high)
        result.append(award('Silver spotlight',[p['id'] for p in players if p['score']==runner],'Next highest score',runner))
    return result[:3]
def finalize(r):
    if r['phase']!='results' or r.get('scored'):return
    score_progress(r,now(),r.get('_last_deadline',0));r['scored']=True
    ps=gameplayers(r)
    r['awards']=match_awards(r,ps)
    if ps:
        high=max(p['score'] for p in ps)
        team_scores=[sum(p['score'] for p in ps if p['team']==team) for team in (0,1)] if r.get('format')=='teams' else None
        for p in ps:
            won=(team_scores[p['team']]>team_scores[1-p['team']]) if team_scores else (p['score']==high and sum(q['score']==high for q in ps)==1)
            p['matches']=p.get('matches',0)+1;p['wins']=p.get('wins',0)+int(won)
        r['mvp']=[p['id'] for p in ps if p['score']==high]
        r['votes']={}
        r.pop('_night_ballot_for',None)
    if r.get('format')=='teams':
        scores=[sum(p['score'] for p in ps if p['team']==team) for team in (0,1)]
        r['team_result']=scores
        r['message']=(r['message']+' • '+('Teams tied' if scores[0]==scores[1] else DEFAULT_NAMES[0 if scores[0]>scores[1] else 1]+' team wins!'))
    if series(r):
        t=r['tournament'];multiplier=2 if r.get('format')=='party_night' and t['round']==5 else 1;rank=sorted(ps,key=lambda p:-p['score']);prior=None;points=0
        for i,p in enumerate(rank):
            if p['score']!=prior:points=max(1,len(rank)-i);prior=p['score']
            t['points'][p['id']]=t['points'].get(p['id'],0)+points*multiplier
        t['history'].append({'mode':r['mode'],'round':t['round'],'scores':{p['id']:p['score'] for p in ps}})
        if t['round']>=t['target'] and ps:
            best=max(t['points'].get(p['id'],0) for p in ps);leaders=[p['id'] for p in ps if t['points'].get(p['id'],0)==best]
            t['ties']=leaders if len(leaders)>1 else []
            if len(leaders)==1:t['winner']=leaders[0]

def reset_positions(r):
    for i,p in enumerate(gameplayers(r)):
        p.update(x=100+(i%4)*235,y=150+(i//4)*240,score=0,alive=True,carry=None,dx=0,dy=0,action=False,last_input=0,vx=0,vy=0,g=1,finished=False,clues=0,evidence=[],strokes=0,dash_until=0,dash_ready=0,cursor_x=W/2,cursor_y=H/2,cursor_visible=False,_score_previous=0,_score_gains=0,_late_score=0)
def start(r,mode):
    promote_queue(r,mode)
    r.update(mode=mode,phase='playing',until=now()+MODES[mode][1],message='',data={},started=now(),scored=False,team_result=None,round_id=secrets.token_hex(4))
    r['mvp']=[];r['votes']={};r['awards']=[];r.pop('_night_ballot_for',None)
    assign_teams(r)
    if series(r):
        if not r.get('tournament'):new_tournament(r)
        r['tournament']['round']+=1
    reset_positions(r);d=r['data'];ps=gameplayers(r)
    conf=r.get('game_config',{}).get(mode,{})
    if mode not in ('tag','party') and isinstance(conf.get('duration'),int) and conf['duration']>0:r['until']=now()+max(20,min(180,conf['duration']))
    REGISTRY[mode].start(r)
    r['_last_deadline']=r['until']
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
    if r['phase']=='playing':REGISTRY[mode].tick(r,dt,t)
def snapshot(r,p):
    t=now()
    d=deepcopy(r['data'])
    players=[{k:deepcopy(v) if isinstance(v,(dict,list,set,tuple)) else v for k,v in q.items() if not k.startswith('_') and k not in ('token','last','last_input','dx','dy','action','memory_index','input_seq','evidence','bot_target','bot_target_until','bot_next','last_chat','last_cheer','profile_id')} for q in gameplayers(r)]
    plugin=REGISTRY.plugins.get(r['mode'])
    if plugin and hasattr(plugin,'public_players'):players=plugin.public_players(r,players)
    for q in players:
        q['dash']=max(0,round(q.pop('dash_until',0)-t,2));q['dash_cooldown']=max(0,round(q.pop('dash_ready',0)-t,2));q['speed_boost']=max(0,round(q.pop('speed_until',0)-t,2))
    if d and r['phase']!='lobby' and plugin and hasattr(plugin,'public'):d=plugin.public(r,p,d)
    controller=r.get('layout')=='shared' and not p.get('display') and not p.get('spectator')
    if controller and r['phase']!='lobby':
        players=[q if q['id']==p['id'] else {k:v for k,v in q.items() if k in SAFE_PEER_FIELDS} for q in players]
        # Controller-only clients never need board geometry, sprites, chess positions or ink.
        allowed={'holder','boom','countdown','round','last_event','recipe','progress','delivered','combo','best_combo','order_flash','stage','stage_until','show_until','memory_progress','voting','role','voted','evidence','collected','required','saboteur','drawer','word','guessed','turn','moving','notice','side','white','black','check','selected','goals','lastTeam','pause','order','lap','laps','gate','lockTime','sparkTime','winningTeam','team'}
        allowed.update(getattr(plugin,'CONTROLLER_KEYS',()))
        allowed.update({'trivia_round','trivia_total','question','options','answered','reveal','correct','explanation','turn_remaining','relay_round','relay_total','pulses','pulse_remaining','event','safe_remaining','timer','ready','remaining','target','next_stop','found','hiding','own_prop','tagger','delivery_target','goalLimit','map','beat','round_remaining','answer_locked','answered_count','flag_mode','pulse_index','pulse_attempted','pulse_feedback','pulse_results','goal_limit','serve','own_prop','map_title','transfer_count','powerups','case_title','case_brief','pack_name','afk_remaining'})
        d={k:v for k,v in d.items() if k in allowed}
    night=night_public(r,p)
    return dict(code=r['code'],host=r['host'],phase=r['phase'],mode=r['mode'],round_id=r.get('round_id',''),seconds=max(0,round(r['until']-t,1)),players=players,you=p['id'],data=d,message=r['message'],display=p.get('display',False),controller=controller,layout=r.get('layout','devices'),format=r.get('format','casual'),round_count=r.get('round_count',3),team_result=deepcopy(r.get('team_result')),tournament=deepcopy(r.get('tournament')),party_night=night,awards=deepcopy(r.get('awards',[])) if r['phase']=='results' else [],catalog=MODES,bot_modes=BOT_MODES,profile=p.get('avatar','robot'),spectator=p.get('spectator',False),queued=p.get('queued',False),queued_count=len(queued_players(r)),chat=deepcopy(r.get('chat',[])),votes=deepcopy(r.get('votes',{})),mvp=list(r.get('mvp',[])),game_config=deepcopy(r.get('game_config',{})),ready_required=r.get('ready_required',False),team_shuffle=r.get('team_shuffle',False),bot_level=r.get('bot_level','normal'),locked=r.get('locked',False),muted=list(r.get('muted',[])),cheers=deepcopy(r.get('cheers',[])),afk_skip=r.get('afk_skip',False),pack_summary=content_packs.pack_summary(r,r['mode']) if r['mode'] in ('trivia','relay','draw','mystery') else None,pack_catalog=PACK_CATALOG if r['phase']=='lobby' else None,spectators=[{'id':q['id'],'name':q['name'],'avatar':q.get('avatar','robot'),'queued':bool(q.get('queued'))} for q in r.get('spectators',{}).values()])

def recover_room(r,exc,stage='tick'):
    """Keep other rooms alive and recover a failed game without logging private fields."""
    _metric_counts['room_errors']+=1
    mode=r.get('mode')
    logging.getLogger('partygrid').warning('%s',json.dumps({'event':'room_recovered','stage':stage,'mode':mode if isinstance(mode,str) and mode in MODES else 'unknown','exception':type(exc).__name__}))
    r.update(phase='lobby',data={},until=0,message='This round was interrupted. Start a new game from the lobby.',tournament=None,team_result=None,scored=True,recover_pending=False,mvp=[],votes={},awards=[])
    r.pop('_night_ballot_for',None)
    if not isinstance(r.get('mode'),str) or r['mode'] not in MODES:r['mode']='tag'
    for p in gameplayers(r):p.update(dx=0,dy=0,score=0,alive=True,finished=False,carry=None,action=False)
    promote_queue(r)

def transport_state(code,token,view='',initial=False):
    """The single LAN/online/browser serialization policy (already viewer-redacted)."""
    r=rooms.get(code)
    try:p=auth(r,token)
    except Exception:
        # Malformed room records have no reliably authenticatable members.
        rooms.pop(code,None);return None
    if not p:return None
    p['last']=now()
    try:
        finalize(r);s=snapshot(r,p)
    except Exception as exc:
        try:recover_room(r,exc,'snapshot');s=snapshot(r,p)
        except Exception:
            rooms.pop(code,None);return None
    # All transports need game definitions only on the initial full snapshot.
    if not initial:s.pop('catalog',None);s.pop('pack_catalog',None)
    if s['phase']!='lobby':
        s.pop('game_config',None);s.pop('chat',None);s.pop('votes',None)
        if s.get('tournament'):s['tournament']={k:v for k,v in s['tournament'].items() if k!='history'}
    if view=='tv':s.pop('chat',None);s.pop('votes',None)
    return s

def remove_member(r,p,reason='left'):
    """A permanent departure aborts an active round, never awards partial scores.
    Shared-screen hosts own the screen: closing it closes the room.
    """
    finalize(r)
    pid=p['id']
    if p.get('display') and not p.get('spectator'):
        rooms.pop(r['code'],None)
        return False
    if p.get('spectator'):
        r.get('spectators',{}).pop(pid,None)
    else:
        if r['phase']=='playing':
            tournament=r.get('tournament')
            if tournament:
                tournament['round']=len(tournament.get('history',[]))
            r.update(phase='lobby',data={},until=0,message='A player left. The round was cancelled.',scored=False,
                     team_result=None,awards=[],mvp=[],recover_pending=bool(tournament),votes={})
            r.pop('_night_ballot_for',None)
            for q in gameplayers(r):q.update(score=0,dx=0,dy=0,action=False,finished=False,alive=True,carry=None)
        r['players'].pop(pid,None)
    r.get('votes',{}).pop(pid,None)
    if pid in r.get('muted',[]):r['muted'].remove(pid)
    if r['host']==pid:
        r['host']=next((q['id'] for q in r['players'].values() if not q.get('bot')),'')
    if not any(not q.get('bot') for q in r['players'].values()) and not r.get('display'):
        rooms.pop(r['code'],None);return False
    return True

def _advance_room(key,r,dt,t):
    # A lobby abandoned by every human consumes scarce room slots. An active
    # host's normal state polling keeps its lobby alive indefinitely.
    humans=[p for p in gameplayers(r) if not p.get('bot')]+([r['display']] if r.get('display') else [])
    if r['phase']=='lobby' and humans and all(t-p.get('last',t)>LOBBY_IDLE_SECONDS for p in humans):
        rooms.pop(key,None);_metric_counts['idle_lobbies_removed']+=1;return
    for p in list(r.get('spectators',{}).values()):
        if t-p['last']>180:remove_member(r,p,'expired')
    for p in list(r['players'].values()):
        if not p.get('bot') and t-p['last']>180:
            if not remove_member(r,p,'expired'):return
    if r.get('display') and t-r['display']['last']>180:
        remove_member(r,r['display'],'expired');return
    if key not in rooms:return
    if r.get('layout')!='shared':
        host=r['players'].get(r['host'])
        if host and not host.get('bot') and t-host.get('last',t)>30:
            successor=next((p for p in r['players'].values() if not p.get('bot') and t-p.get('last',t)<=30),None)
            if successor:r['host']=successor['id']
    if r['phase']=='playing':
        deadline=r['until'];r['_last_deadline']=deadline
        tick(r,dt,t);score_progress(r,t,deadline)
    finalize(r)
def advance(dt,t=None):
    started=time.monotonic();t=now() if t is None else t
    dt=min(.1,max(0,dt))
    for key,r in list(rooms.items()):
        try:_advance_room(key,r,dt,t)
        except Exception as exc:
            try:recover_room(r,exc)
            except Exception:
                # A malformed room record cannot be safely restored.
                rooms.pop(key,None)
    _metric_counts['ticks']+=1;_tick_samples.append((time.monotonic()-started)*1000)

def action(r,p,a):
    if r['phase']!='playing' or not p['alive'] or p['finished'] or p.get('display'):return
    t=now();deadline=r['until'];r['_last_deadline']=deadline
    if t>=deadline:
        tick(r,0,t);finalize(r);return
    REGISTRY[r['mode']].action(r,p,a,t)
    score_progress(r,t,deadline)
    finalize(r)
VALID_OPS={'create','join','spectate','leave','chat','cheer','lock_room','mute','content_pack','ready','vote_game','room_settings','add_bot','kick','transfer','configure','start','next','restart','lobby','input','cursor','action','draw_batch'}
def api(a,source=None):
    if not isinstance(a,dict) or not isinstance(a.get('op'),str) or a['op'] not in VALID_OPS:raise ValueError('Unknown operation')
    op=a['op'];roomcode=str(a.get('code','')).upper()
    if op in ('create','join','spectate'):
        name=str(a.get('name','')).strip()[:20]
        if not name:raise ValueError('Enter your nickname')
        avatar=a.get('avatar','robot')
        if avatar not in AVATARS:avatar='robot'
        if op=='create':
            ADMISSION.create(source,rooms,now())
            if len(rooms)>=200:raise ValueError('Server full')
            roomcode=code()
            while roomcode in rooms:roomcode=code()
            layout='shared' if a.get('layout')=='shared' else 'devices'
            rooms[roomcode]=dict(code=roomcode,host='',phase='lobby',players={},display=None,layout=layout,mode='tag',format='casual',round_count=3,tournament=None,team_result=None,data={},until=0,message='',_admission_source=source)
        r=rooms.get(roomcode)
        if op=='create':
            v7_room.init(r);r['password']=str(a.get('password',''))[:32]
        if op in ('join','spectate'):ADMISSION.join(source,bool(r),roomcode,now())
        if not r:
            ADMISSION.failed_join(source,False,roomcode,now());raise ValueError('Room code not found')
        name=unique_name(r,name)
        if op in ('join','spectate') and r.get('locked'):raise ValueError('This room is locked')
        if op in ('join','spectate') and r.get('password') and not secrets.compare_digest(r['password'].encode(),str(a.get('password','')).encode()):
            ADMISSION.failed_join(source,True,roomcode,now());raise ValueError('Room password required or incorrect')
        queued=op=='join' and r['phase']!='lobby'
        if queued and len(r['players'])+len(queued_players(r))>=8:raise ValueError('Player and waiting seats are full. You can spectate.')
        if op=='spectate' or queued:
            viewers=r.setdefault('spectators',{})
            if len(viewers)>=8:raise ValueError('Spectator seats full')
            p=player(name,'#ffffff',avatar,True);p['spectator']=True;p['queued']=queued;viewers[p['id']]=p
            profile=str(a.get('profile_id',''))
            if re.fullmatch(r'[A-Za-z0-9_-]{8,64}',profile):p['profile_id']=profile
            return dict(code=roomcode,token=p['token'],id=p['id'],display=True,spectator=True,queued=queued,controller=False,layout=r['layout'])
        if r['phase']!='lobby':raise ValueError('Round already started; wait for lobby')
        if len(r['players'])+len(queued_players(r))>=8:raise ValueError('Room is full')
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
    finalize(r)
    if op in ('input','cursor','action','draw_batch'):
        if 'round_id' in a and a['round_id']!=r.get('round_id'):
            raise ValueError('This action belongs to an earlier round')
        if r['phase']=='playing' and now()>=r['until']:
            tick(r,0,now());finalize(r)
            raise ValueError('Round has ended')
    if op=='leave':
        remove_member(r,p)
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
        if p.get('display') or p.get('spectator') or p['id'] not in r['players'] or p.get('bot'):raise ValueError('Players only')
        if r['phase'] not in ('lobby','results'):raise ValueError('Vote between rounds')
        if not isinstance(a.get('mode'),str) or a['mode'] not in MODES:raise ValueError('Unknown game')
        if r.get('format')=='party_night':
            if p.get('display') or p.get('spectator') or a.get('mode') not in night_options(r):raise ValueError('Vote for one of the offered Party Night games between rounds')
            r.setdefault('votes',{})[p['id']]=a['mode']
        elif a.get('mode') in MODES:r.setdefault('votes',{})[p['id']]=a['mode']
    elif op=='room_settings':
        if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host lobby only')
        v7_room.settings(r,a)
    elif op=='add_bot':
        if r['host']!=p['id'] or r['phase']!='lobby' or len(r['players'])+len(queued_players(r))>=8:raise ValueError('Host lobby only, maximum 8')
        c=next(c for c in COLORS if c not in [q['color'] for q in gameplayers(r)])
        q=player('Bot '+str(len([q for q in gameplayers(r) if q.get('bot')])+1),c,'robot');q.update(bot=True,ready=True);r['players'][q['id']]=q
        assign_teams(r)
    elif op in ('kick','transfer'):
        if r['host']!=p['id'] or (op=='transfer' and r['phase']!='lobby'):raise ValueError('Host only (transfer in lobby)')
        tid=str(a.get('player',''));target=r['players'].get(tid) or r.get('spectators',{}).get(tid)
        if not target or tid==r['host']:raise ValueError('Invalid player')
        if op=='kick':
            remove_member(r,target,'removed by host')
        elif not p.get('display') and not target.get('bot') and not target.get('spectator'):r['host']=target['id']
        else:raise ValueError('Cannot transfer TV display or bot')
    elif op=='configure':
        if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host only')
        kind=a.get('format','casual')
        if kind not in ('casual','teams','tournament','party_night'):raise ValueError('Unknown format')
        r.update(format=kind,round_count=5 if kind=='party_night' else max(3,min(10,int(a.get('round_count',3)))),tournament=None,recover_pending=False,votes={})
        r.pop('_night_ballot_for',None)
    elif op=='start':
        if r['host']!=p['id'] or r['phase']!='lobby':raise ValueError('Host only')
        mode=a.get('mode','random')
        if r.get('ready_required') and not all(q.get('ready',True) for q in gameplayers(r)):raise ValueError('Waiting for players to ready up')
        if r.get('format')=='party_night':mode=night_selection(r)
        elif mode=='random':
            options=[m for m in MODES if can_play(r,m)]
            if not options:raise ValueError('No compatible games')
            mode=random.choice(options)
        if not can_play(r,mode):raise ValueError('Choose a game compatible with your player count and format')
        if series(r) and not (r.pop('recover_pending',False) and r.get('tournament')):new_tournament(r)
        start(r,mode)
    elif op=='next':
        if r['host']!=p['id'] or r['phase']!='results' or not series(r):raise ValueError('Host only')
        finalize(r)
        if r['tournament']['round']>=r['tournament']['target']:raise ValueError('Tournament finished')
        start(r,night_selection(r) if r.get('format')=='party_night' else next_tournament_mode(r))
    elif op=='restart':
        if r['host']!=p['id'] or r['phase']!='results':raise ValueError('Host only')
        if r.get('format')=='party_night':raise ValueError('Return to the lobby to start a new Party Night')
        if not can_play(r,r['mode']):raise ValueError('Not enough players for rematch')
        if r.get('format')=='tournament':new_tournament(r)
        start(r,r['mode'])
    elif op=='lobby':
        if r['host']!=p['id']:raise ValueError('Host only')
        r.update(phase='lobby',data={},until=0,message='',tournament=None,team_result=None,recover_pending=False,votes={},awards=[])
        r.pop('_night_ballot_for',None);promote_queue(r)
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
