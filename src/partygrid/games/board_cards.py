"""Original casual tabletop modes for PartyGrid: matching cards, 1–25 Bingo
and a family dice/pawn race. Server-authoritative and dependency-free."""
import random
import math
import time

MODES={
 'cards':('Color Cards',240,2,8,'Match the top card by color or number. Play specials and empty your hand first.','tap',True),
 'bingo':('Bingo 25',180,2,8,'Call numbers from your own shuffled 1–25 board. Complete five lines first.','tap',False),
 'ludo':('Ludo Lane',480,2,4,'Roll a six to leave home, capture rivals, and race four pawns to your finish.','tap',True),
}

CARD_COLORS=('red','yellow','green','blue')
CONTROLLER_KEYS={
 'turn','notice','hand','top_card','active_color','can_play','card_counts','card_direction','card_turn_left','card_draw_allowed',
 'bingo_board','called','bingo_lines','bingo_count','bingo_turn_left','bingo_last','bingo_winners',
 'ludo_seats','ludo_pawns','ludo_roll','ludo_phase','ludo_legal','ludo_turn_left','ludo_home','ludo_last_roll','ludo_target','ludo_quick','ludo_event','ludo_team_mode',
 'card_round','card_rounds','card_stage','card_match_points','card_round_winners','card_turn_duration','card_assist_used','card_assist_partners',
 'bingo_pattern','bingo_target','bingo_progress','bingo_recent','bingo_last_caller',
 'card_pending_draw','card_one_left','card_event','card_theme','card_stack_draw','card_sort_hand',
 'bingo_event','bingo_near','bingo_turn_duration','bingo_theme',
 'ludo_theme','ludo_turn_duration','ludo_capture_bonus','ludo_auto_single','ludo_animation_speed'
}
def config(r,mode):return r.get('game_config',{}).get(mode,{})
def int_conf(value,default,lo,hi):
 return max(lo,min(hi,value)) if type(value) is int else default
def theme_conf(value,allowed):return value if value in allowed else allowed[0]
def team_mode(r):return r.get('format')=='teams' and len(r['players'])>=4
def same_team(r,a,b):return r['players'][a].get('team')==r['players'][b].get('team')
def now():return time.monotonic()
def players(r):return list(r['players'].values())
def finish(r,msg):r.update(phase='results',message=msg,until=0)
def current_players(r,d):return [p for p in d['order'] if p in r['players']]
def next_id(r,d,start=None,steps=1,direction=1):
 order=d['order']
 if not current_players(r,d):return None
 try:i=order.index(start if start is not None else d['turn'])
 except ValueError:i=0
 for _ in range(steps):
  for _ in range(len(order)):
   i=(i+direction)%len(order)
   if order[i] in r['players']:break
 return order[i]
def choose_winner(r,values,high=True):
 if not values:return []
 best=(max if high else min)(values.values())
 return [id for id,v in values.items() if v==best and id in r['players']]
def names(r,ids):return ', '.join(r['players'][id]['name'] for id in ids if id in r['players']) or 'No players'
def coords(a):
 try:
  x,y=float(a['x']),float(a['y'])
  return (x,y) if math.isfinite(x) and math.isfinite(y) else (None,None)
 except (TypeError,ValueError,KeyError):return None,None
def positive_int(x):
 if type(x) is int:return x
 if isinstance(x,str) and x.isdigit() and len(x)<8:return int(x)
 return None
def turn_start(d,pid,t,seconds):
 d['turn']=pid;d['turn_started']=t;d['deadline']=t+seconds

# MATCHING COLOR / NUMBER CARDS
CARDS_TURN=15.
def new_deck():
 deck=[]
 def add(color,rank):deck.append({'id':str(len(deck)+1),'color':color,'rank':rank})
 for co in CARD_COLORS:
  for n in range(10):
   add(co,n)
   if n:add(co,n)
  for rank in ('skip','reverse','plus2'):
   add(co,rank);add(co,rank)
 for _ in range(7):add('wild','wild')
 random.shuffle(deck);return deck
def card_sort(d,pid):
 if d.get('card_sort_hand'):d['hands'][pid].sort(key=lambda c:(c['color'],isinstance(c['rank'],str),str(c['rank']).zfill(3)))
def card_take(d,pid,n=1):
 hand=d['hands'].setdefault(pid,[])
 for _ in range(n):
  if not d['deck']:
   if len(d['discard'])<=1:break
   d['deck']=d['discard'][:-1];d['discard']=d['discard'][-1:];random.shuffle(d['deck'])
  hand.append(d['deck'].pop())
 card_sort(d,pid)
def card_playable(d,c):
 if d.get('card_pending_draw'):return c['rank']=='plus2'
 return c['color']=='wild' or c['color']==d['active_color'] or c['rank']==d['discard'][-1]['rank']
def card_score(r):
 d=r['data']
 for id,p in r['players'].items():p['score']=d.get('card_match_points',{}).get(id,0)*100+max(0,30-len(d['hands'].get(id,[])))
def card_finish(r,winner=None,t=None):
 d=r['data']
 if winner is None and d.get('card_stage')=='play' and d.get('card_pending_draw') and d.get('turn') in r['players']:
  card_take(d,d['turn'],d['card_pending_draw'])
 d['card_pending_draw']=0;counts={id:len(d['hands'].get(id,[])) for id in r['players']}
 if d.get('card_stage')=='between' and winner is None:
  ids=d.get('card_round_winners',[])
 else:
  ids=[winner] if winner in r['players'] else choose_winner(r,counts,False)
  if team_mode(r):
   if winner in r['players']:ids=[id for id in r['players'] if same_team(r,id,winner)]
   else:
    teams={p.get('team',0) for p in players(r)}
    totals={team:sum(counts[id] for id,p in r['players'].items() if p.get('team',0)==team) for team in teams}
    best=min(totals.values());ids=[id for id,p in r['players'].items() if totals[p.get('team',0)]==best]
  for id in ids:d['card_match_points'][id]=d['card_match_points'].get(id,0)+1
  d['card_round_winners']=ids
 # Normal hand completion advances the configured match; global timeout ends it.
 if winner in r['players'] and d['card_round']<d['card_rounds']:
  d['card_stage']='between';d['deadline']=(now() if t is None else t)+3
  d['notice']=names(r,ids)+' won this hand. Next deal soon!';card_score(r);return
 pts={id:d['card_match_points'].get(id,0) for id in r['players']}
 final_ids=choose_winner(r,pts)
 for id,p in r['players'].items():p['score']=pts[id]*100+(100 if id in final_ids else 0)
 d['finished']=True;d['card_stage']='complete';d['winners']=final_ids
 finish(r,names(r,final_ids)+(' wins Color Cards!' if len(final_ids)==1 else ' tie in Color Cards!'))
def cards_deal(r,t):
 d=r['data'];order=list(r['players']);random.shuffle(order);deck=new_deck()
 for card in deck:card['id']=str(d['card_round'])+'-'+card['id']
 d.update(order=order,deck=deck,discard=[],hands={id:[] for id in order},card_direction=1,notice='Match the color or number, or play a wild.',finished=False,card_stage='play',card_assists={},card_pending_draw=0,card_event=None,card_one_left=[])
 for id in order:card_take(d,id,7)
 i=next((i for i,c in enumerate(d['deck']) if type(c['rank']) is int),0)
 top=d['deck'].pop(i);d['discard']=[top];d['active_color']=top['color'];turn_start(d,order[0],t,d['card_turn_duration']);card_score(r)
def cards_start(r,t):
 d=r['data'];conf=config(r,'cards')
 d.update(card_round=1,card_rounds=int_conf(conf.get('rounds'),1,1,5),card_match_points={id:0 for id in r['players']},card_round_winners=[],card_turn_duration=int_conf(conf.get('turnTime'),15,8,30),card_stack_draw=conf.get('stackDraw') is True,card_sort_hand=conf.get('sortHand') is True,card_theme=theme_conf(conf.get('map'),('classic','neon','felt')))
 # Multi-hand matches need extra room time unless the host explicitly set a limit.
 if d['card_rounds']>1 and not conf.get('duration') and 'until' in r:r['until']=max(r['until'],t+d['card_rounds']*240)
 cards_deal(r,t)
def card_advance(r,t,steps=1):
 d=r['data'];turn_start(d,next_id(r,d,steps=steps,direction=d['card_direction']),t,d['card_turn_duration']);card_score(r)
def card_box(i,n):
 # At most 16 cards shown on canvas; every card remains in phone buttons.
 n=min(16,n);cols=min(8,n);rows=(n+7)//8;x=44+(i%8)*109;y=345+(i//8)*94
 return x,y,98,83
def cards_action(r,p,a,t):
 d=r['data'];pid=p['id']
 if d['turn']!=pid or d['finished'] or d['card_stage']!='play' or t>d['deadline']:return
 kind=a.get('kind')
 if kind=='assist':
  # One private card transfer per player per hand, only to an actual teammate.
  if d.get('card_pending_draw') or not team_mode(r) or d['card_assists'].get(pid) or len(d['hands'][pid])<2:return
  target=a.get('target')
  if target not in r['players'] or target==pid or not same_team(r,pid,target):return
  cid=str(a.get('card',''));card=next((c for c in d['hands'][pid] if c['id']==cid),None)
  if card is None:return
  d['hands'][pid].remove(card);d['hands'][target].append(card);card_sort(d,target);d['card_assists'][pid]=True
  d['notice']=p['name']+' passed one private card to a teammate.';card_advance(r,t);return
 if kind not in ('play','draw'):
  x,y=coords(a)
  if x is None:return
  if 782<=x<=922 and 253<=y<=315:kind='draw'
  elif r.get('layout')!='shared':
   for i,c in enumerate(d['hands'][pid][:16]):
    l,u,w,h=card_box(i,len(d['hands'][pid]))
    if l<=x<=l+w and u<=y<=u+h:a=dict(a,card=c['id']);kind='play';break
 if kind=='draw':
  penalty=d.get('card_pending_draw',0);before=len(d['hands'][pid]);card_take(d,pid,penalty or 1);count=len(d['hands'][pid])-before
  d['card_pending_draw']=0;d['notice']=p['name']+(' drew '+str(count)+(' card.' if count==1 else ' cards.') if count else ' passed. Deck exhausted.')
  d['card_event']={'kind':'draw','player':pid,'count':count,'time':t};card_advance(r,t);return
 if kind!='play':return
 cid=str(a.get('card',''));hand=d['hands'][pid];c=next((c for c in hand if c['id']==cid),None)
 if not c or not card_playable(d,c):return
 hand.remove(c);d['discard'].append(c)
 d['active_color']=c['color']
 if c['color']=='wild':
  requested=a.get('color')
  d['active_color']=requested if requested in CARD_COLORS else max(CARD_COLORS,key=lambda co:sum(k['color']==co for k in hand))
 d['notice']=p['name']+' played '+('wild → '+d['active_color'] if c['color']=='wild' else c['color']+' '+str(c['rank']))+'.'
 d['card_event']={'kind':'play','player':pid,'time':t}
 if len(hand)==1:d['notice']+=' ONE CARD LEFT!'
 if not hand:card_finish(r,pid,t);return
 steps=1
 if c['rank']=='reverse':
  d['card_direction']*=-1;d['notice']+=' Direction reversed.'
  # In a duel, reversing acts like skipping.
  if len(r['players'])==2:steps=2
 elif c['rank']=='skip':
  d['notice']+=' Next player skipped.';steps=2
 elif c['rank']=='plus2' and d.get('card_stack_draw'):
  d['card_pending_draw']=min(48,d.get('card_pending_draw',0)+2)
  d['notice']+=' Stack another +2 or draw '+str(d['card_pending_draw'])+'.'
 elif c['rank']=='plus2':
  victim=next_id(r,d,direction=d['card_direction'])
  card_take(d,victim,2);d['notice']+=' '+names(r,[victim])+' draws two and is skipped.';steps=2
 card_advance(r,t,steps)
def cards_tick(r,t):
 d=r['data']
 if d['card_stage']=='between':
  if t>=d['deadline']:
   d['card_round']+=1;cards_deal(r,t)
  return
 if d['turn'] not in r['players']:
  card_advance(r,t);return
 if t>=d['deadline']:
  pid=d['turn'];penalty=d.get('card_pending_draw',0);card_take(d,pid,penalty or 1);d['card_pending_draw']=0
  d['notice']=r['players'][pid]['name']+' timed out and drew '+str(penalty or 1)+'.';d['card_event']={'kind':'draw','player':pid,'count':penalty or 1,'time':t};card_advance(r,t)

# BINGO 1–25: independent hidden board permutations, public called set.
BINGO_TURN=13.;BINGO_X,BINGO_Y,BINGO_SZ=270,84,72
BINGO_LINES=[[i*5+j for j in range(5)] for i in range(5)]+[[i*5+j for i in range(5)] for j in range(5)]+[[i*6 for i in range(5)],[4+i*4 for i in range(5)]]
def bingo_lines(board,called):
 seen=set(called)
 return [i for i,line in enumerate(BINGO_LINES) if all(board[k] in seen for k in line)]
def bingo_pattern(board,called,pattern):
 if pattern=='corners':return sum(board[i] in called for i in (0,4,20,24))
 if pattern=='full-house':return sum(n in called for n in board)
 return len(bingo_lines(board,called))
BINGO_TARGETS={'lines':5,'one-line':1,'two-lines':2,'corners':4,'full-house':25}
def bingo_start(r,t):
 d=r['data'];order=list(r['players']);random.shuffle(order)
 conf=config(r,'bingo');pattern=conf.get('pattern','lines');pattern=pattern if pattern in BINGO_TARGETS else 'lines'
 d.update(order=order,boards={id:random.sample(list(range(1,26)),25) for id in order},called=[],bingo_lines={id:0 for id in order},bingo_progress={id:0 for id in order},bingo_near_private={id:False for id in order},bingo_pattern=pattern,bingo_target=BINGO_TARGETS[pattern],bingo_last=None,bingo_last_caller=None,bingo_recent=[],bingo_winners=[],bingo_event=None,bingo_theme=theme_conf(conf.get('map'),('classic','carnival','night')),bingo_turn_duration=int_conf(conf.get('turnTime'),13,8,30),notice='Call any unmarked number. Complete the selected pattern first.');turn_start(d,order[0],t,d['bingo_turn_duration'])
def bingo_finish(r):
 d=r['data'];vals={id:d['bingo_progress'].get(id,0) for id in r['players']};w=choose_winner(r,vals)
 d['bingo_winners']=w;finish(r,names(r,w)+(' wins Bingo!' if len(w)==1 else ' tie in Bingo!'))
def bingo_call(r,pid,n,t):
 d=r['data']
 if n not in range(1,26) or n in d['called']:return
 d['called'].append(n);d['bingo_event']={'kind':'call','number':n,'time':t};d['bingo_last']=n;d['bingo_last_caller']=pid;d['bingo_recent']=(d['bingo_recent']+[n])[-8:];d['notice']=names(r,[pid])+' called '+str(n)+'.'
 for id in r['players']:
  count=len(bingo_lines(d['boards'][id],d['called']));d['bingo_lines'][id]=count
  progress=bingo_pattern(d['boards'][id],d['called'],d['bingo_pattern']);d['bingo_progress'][id]=progress;r['players'][id]['score']=progress
  board=d['boards'][id];called=d['called'];d['bingo_near_private'][id]=progress<d['bingo_target'] and any(bingo_pattern(board,called+[n],d['bingo_pattern'])>=d['bingo_target'] for n in board if n not in called)
 if max(d['bingo_progress'].get(id,0) for id in r['players'])>=d['bingo_target'] or len(d['called'])>=25:bingo_finish(r);return
 turn_start(d,next_id(r,d),t,d.get('bingo_turn_duration',BINGO_TURN))
def bingo_action(r,p,a,t):
 d=r['data']
 if d['turn']!=p['id'] or t>d['deadline']:return
 n=positive_int(a.get('number'))
 if n is None:
  x,y=coords(a)
  if x is None:return
  col,row=int((x-BINGO_X)//BINGO_SZ),int((y-BINGO_Y)//BINGO_SZ)
  if not (0<=col<5 and 0<=row<5):return
  index=row*5+col;n=index+1 if r.get('layout')=='shared' else d['boards'][p['id']][index]
 bingo_call(r,p['id'],n,t)
def bingo_tick(r,t):
 d=r['data']
 if d['turn'] not in r['players']:turn_start(d,next_id(r,d),t,d.get('bingo_turn_duration',BINGO_TURN));return
 if t>=d['deadline']:
  left=[i for i in range(1,26) if i not in d['called']]
  if left:bingo_call(r,d['turn'],random.choice(left),t)
  else:bingo_finish(r)

# LUDO-STYLE: four pawns, a clockwise 52-cell track, safe squares, six-cell
# personal home lanes. A 6 deploys a pawn; exact roll needed to finish.
LUDO_TURN=15.;LUDO_X,LUDO_Y,LUDO_SZ=270,54,28;GOAL=56
TRACK=[(1,6),(2,6),(3,6),(4,6),(5,6),(6,5),(6,4),(6,3),(6,2),(6,1),(6,0),(7,0),(8,0),
 (8,1),(8,2),(8,3),(8,4),(8,5),(9,6),(10,6),(11,6),(12,6),(13,6),(14,6),(14,7),(14,8),
 (13,8),(12,8),(11,8),(10,8),(9,8),(8,9),(8,10),(8,11),(8,12),(8,13),(8,14),(7,14),(6,14),
 (6,13),(6,12),(6,11),(6,10),(6,9),(5,8),(4,8),(3,8),(2,8),(1,8),(0,8),(0,7),(0,6)]
SAFE={0,8,13,21,26,34,39,47}
YARDS=[[(1.5,1.5),(4.5,1.5),(1.5,4.5),(4.5,4.5)],[(10.5,1.5),(13.5,1.5),(10.5,4.5),(13.5,4.5)],[(10.5,10.5),(13.5,10.5),(10.5,13.5),(13.5,13.5)],[(1.5,10.5),(4.5,10.5),(1.5,13.5),(4.5,13.5)]]
# Yards use center coordinates; grid cells use integer cell coordinates.
def ludo_position(seat,n,pawn=0):
 if n<0:return YARDS[seat][pawn]
 if n<=50:x,y=TRACK[(seat*13+n)%52];return x+.5,y+.5
 k=n-51
 x,y=[(1+k,7),(7,1+k),(13-k,7),(7,13-k)][seat];return x+.5,y+.5
def ludo_legal(d,pid):
 roll=d['ludo_roll']
 if not roll:return []
 return [i for i,n in enumerate(d['ludo_pawns'].get(pid,[])) if (n<0 and roll==6) or (0<=n<GOAL and n+roll<=GOAL)]
def ludo_count(d,pid):return sum(n==GOAL for n in d['ludo_pawns'].get(pid,[]))
def ludo_score(r):
 d=r['data']
 for id,p in r['players'].items():p['score']=sum((100 if n==GOAL else n+1 if n>=0 else 0) for n in d['ludo_pawns'].get(id,()))
def ludo_start(r,t):
 d=r['data'];order=list(r['players']);random.shuffle(order);seats=[0,2] if len(order)==2 else [0,1,2,3][:len(order)]
 conf=config(r,'ludo');quick=conf.get('quick') is True;target=2 if quick else 4;teams=team_mode(r)
 if teams:
  # Opposite seats belong to teammates, so each side has equal routes.
  order=sorted(order,key=lambda id:r['players'][id].get('team',0));seats=[0,2,1,3]
  pairs=dict(zip(order,seats));order=sorted(order,key=lambda id:pairs[id]);seats=[pairs[id] for id in order]
 d.update(order=order,ludo_seats=dict(zip(order,seats)),ludo_pawns={id:[-1]*target for id in order},ludo_roll=0,ludo_last_roll=0,ludo_phase='roll',ludo_target=target,ludo_quick=quick,ludo_team_mode=teams,ludo_event=None,ludo_capture_bonus=conf.get('captureBonus') is True,ludo_auto_single=conf.get('autoSingle') is True,ludo_turn_duration=int_conf(conf.get('turnTime'),15,8,30),ludo_theme=theme_conf(conf.get('map'),('classic','night','mithai')),ludo_animation_speed=theme_conf(conf.get('animationSpeed'),('normal','fast','off')),notice='Roll a 6 to bring a pawn onto its start tile. Exact roll to finish.',ludo_home={id:0 for id in order});turn_start(d,order[0],t,d['ludo_turn_duration'])
def ludo_advance(r,t,again=False):
 d=r['data'];pid=d['turn'] if again and d['turn'] in r['players'] else next_id(r,d)
 for _ in range(len(d['order'])):
  if pid in r['players'] and ludo_count(d,pid)<d['ludo_target']:break
  pid=next_id(r,d,start=pid)
 turn_start(d,pid,t,d.get('ludo_turn_duration',LUDO_TURN))
 d['ludo_roll']=0;d['ludo_phase']='roll';ludo_score(r)
def ludo_finish(r,winner=None):
 d=r['data'];ludo_score(r);vals={id:p['score'] for id,p in r['players'].items()};w=[winner] if winner in r['players'] else choose_winner(r,vals)
 if winner in r['players']:
  if d.get('ludo_team_mode'):w=[id for id in r['players'] if same_team(r,id,winner)]
  for id in w:r['players'][id]['score']+=100
 elif d.get('ludo_team_mode'):
  totals={}
  for id,p in r['players'].items():totals[p.get('team',0)]=totals.get(p.get('team',0),0)+p['score']
  best=max(totals.values());w=[id for id,p in r['players'].items() if totals[p.get('team',0)]==best]
 finish(r,names(r,w)+(' wins Ludo Lane!' if len(w)==1 else ' win/tie Ludo Lane!'))
def ludo_roll(r,p,t):
 d=r['data'];pid=p['id']
 if d['ludo_phase']!='roll':return
 roll=random.randint(1,6);d['ludo_roll']=roll;d['ludo_last_roll']=roll;d['ludo_event']={'kind':'roll','player':pid,'roll':roll,'time':t}
 legal=ludo_legal(d,pid)
 if not legal:
  d['notice']=p['name']+' rolled '+str(roll)+' · no legal pawn. Next player.';ludo_advance(r,t);return
 d['ludo_phase']='move';d['deadline']=t+d.get('ludo_turn_duration',LUDO_TURN)
 d['notice']=p['name']+' rolled '+str(roll)+'. Choose a highlighted pawn.'
 if d.get('ludo_auto_single') and len(legal)==1:ludo_move(r,p,legal[0],t,automatic=True)
def ludo_move(r,p,i,t,automatic=False):
 d=r['data'];pid=p['id'];roll=d['ludo_roll'];seat=d['ludo_seats'][pid];pawn=d['ludo_pawns'][pid]
 if i not in ludo_legal(d,pid) or d['ludo_phase']!='move':return
 old=pawn[i];n=0 if old<0 else old+roll;pawn[i]=n;captured=0;victims=[]
 if n<=50:
  j=(seat*13+n)%52
  if j not in SAFE:
   for other,pts in d['ludo_pawns'].items():
    if other==pid or other not in r['players'] or (d.get('ludo_team_mode') and same_team(r,pid,other)):continue
    for k,q in enumerate(pts):
     if 0<=q<=50 and (d['ludo_seats'][other]*13+q)%52==j:pts[k]=-1;captured+=1;victims.append({'player':other,'pawn':k,'old':q})
 d['ludo_home'][pid]=ludo_count(d,pid)
 d['notice']=p['name']+(' auto-moved pawn ' if automatic else ' moved pawn ')+str(i+1)+('. Captured '+str(captured)+'!' if captured else ' · home!' if n==GOAL else '.')
 ludo_score(r)
 d['ludo_event']={'kind':'move','player':pid,'pawn':i,'old':old,'new':n,'captured':captured,'victims':victims,'home':n==GOAL,'roll':roll,'automatic':automatic,'time':t}
 if d['ludo_home'][pid]==d['ludo_target']:
  if not d.get('ludo_team_mode') or all(ludo_count(d,id)==d['ludo_target'] for id in r['players'] if same_team(r,id,pid)):
   ludo_finish(r,pid);return
 # Six grants an extra roll. No stack blockade rule, safe stars prevent captures.
 again=roll==6 or (captured>0 and d.get('ludo_capture_bonus'))
 if again:d['notice']+=' Roll again!'
 ludo_advance(r,t,again)
def ludo_action(r,p,a,t):
 d=r['data'];pid=p['id']
 if d['turn']!=pid or t>d['deadline']:return
 kind=a.get('kind');i=positive_int(a.get('pawn'))
 if kind not in ('roll','pawn'):
  x,y=coords(a)
  if x is None:return
  if d['ludo_phase']=='roll' and 728<=x<=922 and 351<=y<=418:kind='roll'
  elif d['ludo_phase']=='move':
   choices=ludo_legal(d,pid);closest=None;best=27
   for k in choices:
    gx,gy=ludo_position(d['ludo_seats'][pid],d['ludo_pawns'][pid][k],k);dist=math.hypot(x-(LUDO_X+gx*LUDO_SZ),y-(LUDO_Y+gy*LUDO_SZ))
    if dist<best:best=dist;closest=k
   if closest is not None:i=closest;kind='pawn'
 if kind=='roll':ludo_roll(r,p,t)
 elif kind=='pawn' and i is not None:ludo_move(r,p,i,t)
def ludo_tick(r,t):
 d=r['data']
 if d['turn'] not in r['players']:ludo_advance(r,t);return
 if t>=d['deadline']:
  p=r['players'][d['turn']]
  if d['ludo_phase']=='roll':ludo_roll(r,p,t)
  else:
   legal=ludo_legal(d,p['id'])
   if legal:ludo_move(r,p,random.choice(legal),t)
   else:ludo_advance(r,t)

def start(r):
 fn={'cards':cards_start,'bingo':bingo_start,'ludo':ludo_start}[r['mode']]
 fn(r,r.get('started',now()))
def tick(r,dt,t):
 if r['phase']!='playing':return
 {'cards':cards_tick,'bingo':bingo_tick,'ludo':ludo_tick}[r['mode']](r,t)
def action(r,p,a,t):
 if r['phase']!='playing' or p['id'] not in r['players']:return
 {'cards':cards_action,'bingo':bingo_action,'ludo':ludo_action}[r['mode']](r,p,a,t)
def timeout(r):
 {'cards':card_finish,'bingo':bingo_finish,'ludo':ludo_finish}[r['mode']](r)
def bot_step(r,p,t):
 d=r['data'];pid=p['id']
 if d.get('turn')!=pid or t-d.get('turn_started',t)<.65 or t<p.get('table_bot_after',0):return
 p['table_bot_after']=t+.65
 if r['mode']=='cards':
  if d['card_stage']!='play':return
  playable=[c for c in d['hands'][pid] if card_playable(d,c)]
  if playable:action(r,p,{'kind':'play','card':random.choice(playable)['id']},t)
  else:action(r,p,{'kind':'draw'},t)
 elif r['mode']=='bingo':
  left=[n for n in range(1,26) if n not in d['called']]
  if left:
   # Simple strategic choice, never sees opponents' private boards.
   board=d['boards'][pid];best=max(left,key=lambda n:(bingo_pattern(board,d['called']+[n],d['bingo_pattern']),random.random()))
   action(r,p,{'kind':'call','number':best},t)
 else:
  if d['ludo_phase']=='roll':action(r,p,{'kind':'roll'},t)
  else:
   legal=ludo_legal(d,pid)
   if legal:action(r,p,{'kind':'pawn','pawn':random.choice(legal)},t)

def public(r,p,d):
 """Project hidden state for this viewer; no private deck/board on the TV."""
 pid=p['id'];t=now();remaining=max(0,round(d.pop('deadline')-t,2));d.pop('turn_started',None)
 if r['mode']=='cards':
  d['card_turn_left']=remaining;d['hand']=d['hands'].get(pid,[]) if not p.get('display') else []
  d['card_counts']={id:len(h) for id,h in d['hands'].items() if id in r['players']}
  d['can_play']=[c['id'] for c in d['hand'] if card_playable(d,c)] if d['turn']==pid and d['card_stage']=='play' else []
  d['card_draw_allowed']=d['turn']==pid and r['phase']=='playing' and d['card_stage']=='play'
  d['card_assist_used']=bool(d['card_assists'].get(pid));d.pop('card_assists',None)
  d['card_one_left']=[id for id,count in d['card_counts'].items() if count==1]
  if d.get('card_event'):
   d['card_event']['age']=max(0,round(t-d['card_event'].pop('time'),2))
   if d['card_event']['age']>1.2:d['card_event']=None
  d['card_assist_partners']=[id for id in r['players'] if id!=pid and pid in r['players'] and team_mode(r) and same_team(r,pid,id)] if d['card_draw_allowed'] and not d.get('card_pending_draw') else []
  d['top_card']=d['discard'][-1];d.pop('hands',None);d.pop('deck',None);d.pop('discard',None)
 elif r['mode']=='bingo':
  d['bingo_turn_left']=remaining;d['bingo_board']=d['boards'].get(pid,[]) if not p.get('display') else []
  d['bingo_count']=len(d['called']);d.pop('boards',None)
  near=d.pop('bingo_near_private',{});d['bingo_near']=bool(d['bingo_board'] and r['phase']=='playing' and near.get(pid))
  if d.get('bingo_event'):
   d['bingo_event']['age']=max(0,round(t-d['bingo_event'].pop('time'),2))
   if d['bingo_event']['age']>1.2:d['bingo_event']=None
 elif r['mode']=='ludo':
  d['ludo_turn_left']=remaining;d['ludo_legal']=ludo_legal(d,pid) if d['turn']==pid and d['ludo_phase']=='move' else []
  if d.get('ludo_event'):
   d['ludo_event']['age']=max(0,round(t-d['ludo_event'].pop('time'),2))
   if d['ludo_event']['age']>1.5:d['ludo_event']=None
 return d
