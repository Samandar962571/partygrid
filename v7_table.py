"""Fresh standalone party games: Trivia, a shared Minesweeper race,
rotating Pictionary, and a silent visual timing challenge. Standard library only."""
import math
import random
import time
import re
from collections import deque

MODES = {
    'trivia': ('Trivia Showdown', 96, 2, 8, 'Answer eight quick questions. Correct answers earn speed bonuses.', 'tap', True),
    'mines': ('Minesweeper Race', 125, 2, 8, 'Race to uncover safe cells on a shared field. Mines cost points!', 'tap', False),
    'relay': ('Pictionary Relay', 224, 2, 8, 'Take turns drawing mystery words and score for every correct guess.', 'draw', False),
    'pulse': ('Pulse Tap', 32, 2, 8, 'Tap in sync with the visual pulse. Each beat is one attempt.', 'tap', True),
}

# Original, family-friendly questions. No licensed show, lyrics or music.
QUESTIONS = [
 ('Which planet is largest?', ['Earth','Neptune','Jupiter','Mars'], 2, 'Jupiter is the largest planet in our solar system.'),
 ('How many sides does a hexagon have?', ['5','6','7','8'], 1, 'A hexagon has six sides.'),
 ('Which animal is a mammal?', ['Shark','Octopus','Dolphin','Salmon'], 2, 'Dolphins breathe air and nurse their young.'),
 ('What is the largest ocean?', ['Atlantic','Indian','Arctic','Pacific'], 3, 'The Pacific is larger than any other ocean.'),
 ('What colour do blue and yellow paint usually make?', ['Green','Purple','Orange','Red'], 0, 'Blue and yellow pigments commonly mix to make green.'),
 ('Which is a prime number?', ['9','15','21','17'], 3, '17 is divisible only by itself and 1.'),
 ('Which instrument has black and white keys?', ['Violin','Piano','Trumpet','Flute'], 1, 'A piano keyboard contains white and black keys.'),
 ('How many minutes are in two and a half hours?', ['120','135','150','180'], 2, '150 = 2 × 60 + 30.'),
 ('Which fruit traditionally grows on a vine?', ['Grape','Apple','Peach','Pear'], 0, 'Grapes grow on climbing vines.'),
 ('What is H₂O commonly called?', ['Salt','Water','Sugar','Oxygen'], 1, 'Two hydrogen atoms and one oxygen atom make water.'),
 ('Which continent is the Sahara mostly on?', ['Asia','Europe','Africa','Australia'], 2, 'The Sahara spans northern Africa.'),
 ('Which shape has no corners?', ['Triangle','Rectangle','Pentagon','Circle'], 3, 'A circle has a smooth, continuous edge.'),
 ('Which season follows spring?', ['Summer','Winter','Autumn','Spring'], 0, 'In the temperate seasonal cycle, summer follows spring.'),
 ('How many bits make a byte?', ['4','16','8','32'], 2, 'A standard byte contains eight bits.'),
 ('How many players on the court per basketball team?', ['4','5','6','7'], 1, 'Standard basketball has five players per team on court.'),
 ('Which gas do plants take in during photosynthesis?', ['Carbon dioxide','Helium','Hydrogen','Neon'], 0, 'Photosynthesis uses carbon dioxide and water.'),
 ('What is 12 × 9?', ['98','108','118','128'], 1, '12 × 9 = 108.'),
 ('Which city is the capital of Japan?', ['Osaka','Kyoto','Tokyo','Nagoya'], 2, 'Tokyo is Japan’s capital.'),
 ('What does CPU stand for?', ['Central Processing Unit','Core Power Utility','Computer Pixel Unit','Central Print Utility'], 0, 'The CPU executes computer instructions.'),
 ('Which animal has eight legs?', ['Ant','Crab','Butterfly','Spider'], 3, 'Spiders have eight legs.'),
 ('How many strings are on a standard violin?', ['3','4','5','6'], 1, 'A violin normally has four strings.'),
 ('Which planet is closest to the Sun?', ['Venus','Earth','Mercury','Mars'], 2, 'Mercury orbits closest to the Sun.'),
 ('What is the square root of 81?', ['7','8','9','10'], 2, '9 × 9 = 81.'),
 ('Which food is usually made by fermenting milk?', ['Yogurt','Pasta','Jam','Popcorn'], 0, 'Yogurt cultures ferment milk.'),
 ('Which of these is not a planet?', ['Saturn','Uranus','Neptune','Moon'], 3, 'The Moon is Earth’s natural satellite.'),
 ('Which unit measures electrical resistance?', ['Watt','Ohm','Litre','Pascal'], 1, 'Electrical resistance is measured in ohms.'),
]
WORDS = ['rainbow','sandcastle','penguin','rocket','bicycle','telescope','ice cream','umbrella','kangaroo','lighthouse','guitar','cactus','backpack','popcorn','snowman','pancakes','hot air balloon','firefly','jellyfish','wheelbarrow','sailboat','skateboard','cupcake','octopus','waterfall','butterfly','mountain','treasure chest','drum','submarine','kite','tractor','trophy','mushroom','robot','sunglasses','pizza','tent','palm tree','teapot']
PALETTE=['#243349','#ef6262','#f3bd31','#3aab7d','#397fe8','#9b60e5','#ffffff']
W,H=960,540

def clamp(x,lo,hi):return min(hi,max(lo,x))
def players(r):return list(r['players'].values())
def now():return time.monotonic()
def finish(r, label):
    ps=players(r);best=max((p['score'] for p in ps),default=0);leaders=[p['name'] for p in ps if p['score']==best]
    winner=' · tied: '+', '.join(leaders) if len(leaders)>1 else ' · '+(leaders[0]+' wins!' if leaders else 'Complete')
    r.update(phase='results',message=label+winner,until=0)
def point(a):
    try:
        x,y=float(a['x']),float(a['y'])
        return (x,y) if math.isfinite(x) and math.isfinite(y) else (None,None)
    except (KeyError,TypeError,ValueError):return None,None
def elapsed(r):return r.get('started',now())
def event(p,kind,t,**kw):return dict(player=p['id'],kind=kind,time=t,**kw)

# Trivia: answer card rectangles, one attempt per question.
TRIVIA_BOXES=[(55,238,415,88),(490,238,415,88),(55,339,415,88),(490,339,415,88)]
def choice_of(a):
    choice=a.get('choice')
    if type(choice) is int and 0<=choice<4:return choice
    if isinstance(choice,str) and choice.upper() in ('A','B','C','D'):return ord(choice.upper())-ord('A')
    x,y=point(a)
    if x is not None:
        for i,(l,u,w,h) in enumerate(TRIVIA_BOXES):
            if l<=x<=l+w and u<=y<=u+h:return i
    return None
def trivia_question(d,t):
    q,options,correct,explain=d['deck'][d['trivia_round']-1]
    indices=list(range(4));random.shuffle(indices)
    d.update(question=q,options=[options[i] for i in indices],correct=indices.index(correct),explanation=explain,answered={},stage='answer',deadline=t+9.,event=None)
def trivia_start(r,t):
    d=r['data'];d.update(deck=random.sample(QUESTIONS,min(8,len(QUESTIONS))),trivia_round=1,trivia_total=8);trivia_question(d,t)
def trivia_reveal(r,t):
    d=r['data']
    if d['stage']!='answer':return
    for id,res in d['answered'].items():
        if id in r['players']:r['players'][id]['score']+=res['points']
    d['stage']='reveal';d['deadline']=t+2.4
def trivia_action(r,p,a,t):
    d=r['data'];i=choice_of(a)
    if i is None or d['stage']!='answer' or t>=d['deadline'] or p['id'] in d['answered']:return
    correct=i==d['correct']
    pts=100+int(max(0,d['deadline']-t)*7) if correct else 0
    d['answered'][p['id']]={'choice':i,'points':pts,'correct':correct}
    if len(d['answered'])>=len(r['players']):trivia_reveal(r,t)
def trivia_tick(r,t):
    d=r['data']
    if d['stage']=='answer' and (t>=d['deadline'] or len(d['answered'])>=len(r['players'])):trivia_reveal(r,t)
    elif d['stage']=='reveal' and t>=d['deadline']:
        if d['trivia_round']>=d['trivia_total']:finish(r,'Quiz complete')
        else:d['trivia_round']+=1;trivia_question(d,t)

# Minesweeper race: first reveal and its neighbours are always safe. Hidden
# counts are never sent to clients. Flooded safe tiles award their revealer.
MX,MY,MC,MR,MCELL,MINES=72,92,12,8,48,14
def mine_neighbours(i):
    x,y=i%MC,i//MC
    return [yy*MC+xx for yy in range(max(0,y-1),min(MR,y+2)) for xx in range(max(0,x-1),min(MC,x+2)) if (xx,yy)!=(x,y)]
def mine_cell(a):
    n=a.get('cell')
    if type(n) is int and 0<=n<MC*MR:return n
    x,y=point(a)
    if x is None:return None
    col,row=int((x-MX)//MCELL),int((y-MY)//MCELL)
    return row*MC+col if 0<=col<MC and 0<=row<MR else None
def mines_start(r,t):
    r['data'].update(mines=None,counts=[],revealed={},flags={},flag_modes={},safe_remaining=MC*MR-MINES,event=None,notice='Find safe squares. Your first reveal is safe.',complete=False,rows=MR,cols=MC,total_mines=MINES)
def mines_deal(d,i):
    safe={i,*mine_neighbours(i)};d['mines']=random.sample([x for x in range(MC*MR) if x not in safe],MINES)
    mine=set(d['mines']);d['counts']=[-1 if x in mine else sum(j in mine for j in mine_neighbours(x)) for x in range(MC*MR)]
def mines_finish(r):
    d=r['data']
    if d['complete']:return
    d['complete']=True
    mine=set(d['mines'] or [])
    for i,id in d['flags'].items():
        if id in r['players']:
            p=r['players'][id];p['score']=max(0,p['score']+(1 if int(i) in mine else -1))
    finish(r,'Minefield cleared' if d['safe_remaining']==0 else 'Time up')
def mines_action(r,p,a,t):
    d=r['data'];x,y=point(a)
    if d['complete']:return
    if (x is not None and 684<=x<=922 and 376<=y<=430) or a.get('kind')=='flag_mode':
        d['flag_modes'][p['id']]=not d['flag_modes'].get(p['id'],False);return
    i=mine_cell(a)
    if i is None or str(i) in d['revealed']:return
    k=str(i)
    if a.get('kind')=='flag' or a.get('flag') is True or d['flag_modes'].pop(p['id'],False):
        if d['flags'].get(k)==p['id']:
            del d['flags'][k];d['notice']=p['name']+' removed a flag.'
        elif k not in d['flags'] and len(d['flags'])<MINES:
            d['flags'][k]=p['id'];d['notice']=p['name']+' marked a possible mine.'
        return
    if k in d['flags']:
        # Flag owner may remove protection before the next reveal; others
        # cannot steal a flagged cell by accident.
        d['notice']='Flagged square. Its owner can unflag it.';return
    if d['mines'] is None:mines_deal(d,i)
    if d['counts'][i]==-1:
        d['revealed'][k]=p['id'];p['score']=max(0,p['score']-4)
        d['notice']=p['name']+' hit a mine! −4 points';d['event']=event(p,'mine',t,cell=i);return
    # BFS flood fill zeroes and their safe adjacent numbered boundary.
    q=deque([i]);n=0
    while q:
        j=q.popleft();key=str(j)
        if key in d['revealed'] or key in d['flags'] or d['counts'][j]==-1:continue
        d['revealed'][key]=p['id'];n+=1
        if d['counts'][j]==0:q.extend(mine_neighbours(j))
    d['safe_remaining']-=n;p['score']+=n
    d['notice']=p['name']+' found '+str(n)+(' safe square' if n==1 else ' safe squares')+'!'
    d['event']=event(p,'safe',t,cell=i,count=n)
    if d['safe_remaining']<=0:mines_finish(r)

# Pictionary relay. Every connected player gets one chance to draw.
def relay_round(r,t):
    d=r['data']
    while d['relay_round']<d['relay_total'] and d['order'][d['relay_round']] not in r['players']:d['relay_round']+=1
    if d['relay_round']>=d['relay_total']:finish(r,'Relay complete');return
    d.update(drawer=d['order'][d['relay_round']],word=d['words'][d['relay_round']],lines=[],guesses=[],guessed=[],stage='draw',deadline=t+22.,event=None)
def relay_start(r,t):
    d=r['data'];order=[p['id'] for p in players(r)];random.shuffle(order)
    d.update(order=order,words=random.sample(WORDS,len(order)),relay_round=0,relay_total=len(order));relay_round(r,t)
def normalize(s):return ''.join(re.findall(r'[a-z0-9]+',s.casefold()))
def relay_reveal(d,t):d['stage']='reveal';d['deadline']=t+2.6
def relay_action(r,p,a,t):
    d=r['data']
    if d['stage']!='draw' or t>=d['deadline']:return
    if p['id']==d['drawer']:
        if a.get('clear') is True:d['lines']=[];return
        pts=a.get('line')
        if isinstance(pts,list) and len(pts) in (4,6) and len(d['lines'])<2200 and all(type(x) in (float,int) and math.isfinite(x) for x in pts[:4]):
            color=pts[4] if len(pts)==6 and pts[4] in PALETTE else PALETTE[0]
            width=pts[5] if len(pts)==6 and pts[5] in (3,6,12,20) else 6
            d['lines'].append([clamp(x,0,W if i%2==0 else H) for i,x in enumerate(pts[:4])]+[color,width])
        return
    if p['id'] in d['guessed']:return
    guess=str(a.get('guess','')).strip()[:60]
    if not guess:return
    correct=normalize(guess)==normalize(d['word'])
    if correct:
        d['guessed'].append(p['id']);p['score']+=10+int(max(0,d['deadline']-t)/5)
        if d['drawer'] in r['players']:r['players'][d['drawer']]['score']+=5
        d['event']=event(p,'correct',t);d['guesses'].append({'name':p['name'],'text':'guessed correctly!'})
        if all(q['id']==d['drawer'] or q['id'] in d['guessed'] for q in players(r)):relay_reveal(d,t)
    else:d['guesses'].append({'name':p['name'],'text':guess})
    d['guesses']=d['guesses'][-12:]
def relay_tick(r,t):
    d=r['data']
    if d['stage']=='draw' and (t>=d['deadline'] or d['drawer'] not in r['players'] or all(q['id']==d['drawer'] or q['id'] in d['guessed'] for q in players(r))):relay_reveal(d,t)
    elif d['stage']=='reveal' and t>=d['deadline']:
        d['relay_round']+=1;relay_round(r,t)

# Original visual timing exercise only. No soundtrack, melody or audio asset.
def pulse_start(r,t):
    d=r['data'];schedule=[t+3.5]
    while len(schedule)<16:schedule.append(schedule[-1]+random.choice((1.10,1.28,1.46,1.62)))
    d.update(schedule=schedule,attempts={p['id']:{} for p in players(r)},last_tap={},feedback={},event=None,notice='Tap when the shrinking ring meets the target. One attempt per beat.')
def pulse_action(r,p,a,t):
    # Direct button (kind=tap) or any valid board tap.
    if a.get('kind')!='tap' and point(a)[0] is None:return
    d=r['data'];pid=p['id']
    if t<d['schedule'][0]-.8 or t>d['schedule'][-1]+.8 or t-d['last_tap'].get(pid,-100)<.22:return
    i=min(range(len(d['schedule'])),key=lambda k:abs(t-d['schedule'][k]))
    tried=d['attempts'].setdefault(pid,{})
    if str(i) in tried:return
    d['last_tap'][pid]=t;err=abs(t-d['schedule'][i])
    pts=10 if err<=.14 else 6 if err<=.30 else 0
    tried[str(i)]=pts;p['score']+=pts
    d['feedback'][pid]=event(p,'perfect' if pts==10 else 'good' if pts else 'miss',t,points=pts)
def pulse_tick(r,t):
    if t>r['data']['schedule'][-1]+.85:finish(r,'Pulse challenge complete')

def start(r):
    t=elapsed(r);fn={'trivia':trivia_start,'mines':mines_start,'relay':relay_start,'pulse':pulse_start}.get(r['mode'])
    if fn:fn(r,t)
def tick(r,dt,t):
    fn={'trivia':trivia_tick,'relay':relay_tick,'pulse':pulse_tick}.get(r['mode'])
    if fn:fn(r,t)
def action(r,p,a,t):
    if r['phase']!='playing':return
    fn={'trivia':trivia_action,'mines':mines_action,'relay':relay_action,'pulse':pulse_action}.get(r['mode'])
    if fn:fn(r,p,a,t)
def timeout(r):
    if r['mode']=='mines':mines_finish(r)
    elif r['mode']=='relay':
        r['data']['stage']='reveal';finish(r,'Relay complete')
    elif r['mode']=='trivia':
        trivia_reveal(r,now());finish(r,'Quiz complete')
    else:finish(r,'Pulse challenge complete')

def timed_event(e,t):
    if not e:return None
    e=dict(e);e['age']=max(0,round(t-e.pop('time',t),3))
    return e if e['age']<2.3 else None

def public(r,p,d):
    """Deep copy supplied by server. Redact hidden answers/words/mines."""
    t=now();mode=r['mode'];pid=p['id']
    if mode=='trivia':
        d.pop('deck',None);d['turn_remaining']=max(0,round(d.pop('deadline')-t,2))
        responses=d['answered'];d['answered_count']=len(responses)
        d['answer_locked']=pid in responses
        if d['stage']=='answer':
            d.pop('correct',None);d.pop('explanation',None)
            d['answered']={id:True for id in responses}
        else:d['reveal']=True
    elif mode=='mines':
        mines=set(d.pop('mines') or []);counts=d.pop('counts')
        d['event']=timed_event(d.get('event'),t)
        d['cells']=[]
        for i in range(MC*MR):
            key=str(i);owner=d['revealed'].get(key)
            if owner is not None:d['cells'].append({'state':'mine' if i in mines else 'safe','count':counts[i],'owner':owner})
            elif d['complete'] and i in mines:d['cells'].append({'state':'mine','count':-1})
            elif key in d['flags']:d['cells'].append({'state':'flag','owner':d['flags'][key]})
            else:d['cells'].append({'state':'hidden'})
        d.pop('revealed',None);d.pop('flags',None);d['flag_mode']=d.get('flag_modes',{}).get(pid,False)
    elif mode=='relay':
        d.pop('words',None);d['turn_remaining']=max(0,round(d.pop('deadline')-t,2))
        d['event']=timed_event(d.get('event'),t);d['relay_round']=min(d['relay_total'],d['relay_round']+1)
        if pid!=d['drawer'] and d['stage']!='reveal' and r['phase']=='playing':d['word']=''
    elif mode=='pulse':
        schedule=d.pop('schedule');d.pop('last_tap',None);attempts=d.pop('attempts');feedback=d.pop('feedback');i=next((i for i,b in enumerate(schedule) if t<b+.31),len(schedule)-1)
        d['pulse_remaining']=round(schedule[i]-t,3)
        d['pulse_index']=i+1;d['pulses']=len(schedule);d['pulse_attempted']=str(i) in attempts.get(pid,{})
        d['pulse_feedback']=timed_event(feedback.get(pid),t)
        d['pulse_results']={id:timed_event(e,t) for id,e in feedback.items() if timed_event(e,t)}
    return d
