"""Fresh standalone party games: Trivia, a shared Minesweeper race,
rotating Pictionary, and a silent visual timing challenge. Standard library only."""
import math
import random
import time
from collections import deque
from partygrid import content_packs

MODES = {
    'trivia': ('Trivia Showdown', 96, 2, 8, 'Answer eight quick questions. Correct answers earn speed bonuses.', 'tap', True),
    'mines': ('Minesweeper Race', 125, 2, 8, 'Race to uncover safe cells on a shared field. Mines cost points!', 'tap', False),
    'relay': ('Pictionary Relay', 224, 2, 8, 'Take turns drawing mystery words and score for every correct guess.', 'draw', True),
    'pulse': ('Pulse Tap', 32, 2, 8, 'Tap in sync with the visual pulse. Each beat is one attempt.', 'tap', True),
}

# Backward-compatible aliases for default content; pack selection lives in content_packs.
QUESTIONS = content_packs.GENERAL_QUESTIONS
WORDS = content_packs.GENERAL_WORDS
CONTROLLER_KEYS = {"pack_id","pack_name","difficulty","trivia_streaks","trivia_best_streak","trivia_multiplier","trivia_answer_time",
    "relay_hint","relay_eligible","relay_team_mode","relay_gallery","relay_turn_seconds","relay_one_line","pulse_combo","pulse_accuracy","pulse_stats","pulse_window","pulse_offset_ms","pulse_lanes","pulse_lane","pulse_notes","pulse_tempo","mine_difficulty","total_mines","theme","team_lives","team_lives_total","trivia_lifeline_available","trivia_eliminated","trivia_category","trivia_catchup"}
PALETTE=['#243349','#ef6262','#f3bd31','#3aab7d','#397fe8','#9b60e5','#ffffff']
W,H=960,540

def config(r,mode):return r.get('game_config',{}).get(mode,{})
def option(r,mode,key,allowed,default):
    value=config(r,mode).get(key,default)
    return value if value in allowed else default
def difficulty(r,mode):
    value=config(r,mode).get('difficulty','normal')
    return value if value in ('easy','normal','hard') else 'normal'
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

# The category decks are original question wording, using stable general facts.
TRIVIA_CATEGORIES={
'science':[
 ('Which organ pumps blood?', ['Heart','Lung','Kidney','Brain'],0,'The heart circulates blood.'),
 ('Which planet has the Great Red Spot?', ['Jupiter','Mercury','Earth','Mars'],0,'Jupiter has a long-lived giant storm.'),
 ('Where does photosynthesis mainly happen?', ['Leaves','Roots','Seeds','Flowers only'],0,'Leaves contain chlorophyll-rich cells.'),
 ('What is the centre of an atom called?', ['Nucleus','Molecule','Orbit','Bond'],0,'The nucleus contains protons and neutrons.'),
 ('Which force pulls objects toward Earth?', ['Gravity','Friction','Magnetism only','Buoyancy'],0,'Gravity attracts masses.'),
 ('Which material normally conducts electricity best?', ['Copper','Dry wood','Rubber','Glass'],0,'Copper is a good electrical conductor.'),
 ('What does a thermometer measure?', ['Temperature','Speed','Mass','Distance'],0,'A thermometer measures temperature.'),
 ('What causes a solar eclipse?', ['Moon blocks Sun','Earth blocks Moon','Clouds form','Sun changes size'],0,'The Moon passes between Earth and the Sun.'),
 ('Which state has a fixed shape and volume?', ['Solid','Liquid','Gas','Plasma'],0,'Solids retain shape and volume.'),
 ('Which unit measures electric current?', ['Ampere','Metre','Second','Kilogram'],0,'Current is measured in amperes.'),
 ('What carries genetic information?', ['DNA','Water','Starch','Salt'],0,'DNA encodes inherited information.'),
 ('Which gas is most abundant in Earth’s atmosphere?', ['Nitrogen','Oxygen','Hydrogen','Carbon dioxide'],0,'Nitrogen makes up roughly 78 percent.')],
'cricket':[
 ('How many legal deliveries form an over?', ['Six','Four','Eight','Ten'],0,'An over consists of six legal balls.'),
 ('How many wickets stand at each end?', ['Three stumps','Five stumps','Two stumps','One stump'],0,'Three stumps form a wicket.'),
 ('What is a score of zero called for a dismissed batter?', ['Duck','Eagle','Birdie','Ace'],0,'A batter dismissed without scoring has a duck.'),
 ('What is 100 individual runs called?', ['Century','Half-century','Over','Maiden'],0,'One hundred runs is a century.'),
 ('How many players in a standard team?', ['11','9','7','15'],0,'A standard cricket team fields eleven players.'),
 ('What is the central playing strip?', ['Pitch','Court','Track','Lane'],0,'Bowling and batting occur on the pitch.'),
 ('How many runs for a ball clearing the boundary on the full?', ['6','4','2','1'],0,'A legal hit over the boundary without touching ground earns six.'),
 ('Which person judges a delivery?', ['Umpire','Goalkeeper','Caddie','Linebacker'],0,'The umpire applies the laws.'),
 ('What is the protective leg equipment called?', ['Pads','Skates','Gloves only','Boots only'],0,'Batting pads protect the legs.'),
 ('What is a period of batting called?', ['Innings','Quarter','Set','Lap'],0,'An innings is a period of batting.'),
 ('How many runs for a hit reaching the boundary after bouncing?', ['4','6','3','5'],0,'The standard ground boundary earns four.'),
 ('What follows a coin toss before play?', ['Choice to bat or field','A penalty kick','A jump ball','A free throw'],0,'The winning captain chooses batting or fielding.')],
'cinema':[
 ('Who usually guides a film performance?', ['Director','Projectionist','Cashier','Audience'],0,'The director guides the film’s creative execution.'),
 ('What is a film script also called?', ['Screenplay','Scorecard','Blueprint','Roster'],0,'A screenplay describes scenes and dialogue.'),
 ('Which role assembles filmed scenes?', ['Editor','Stunt coordinator','Ticket clerk','Set painter'],0,'The editor selects and arranges footage.'),
 ('What is a storyboard?', ['Sequence of planned shots','Audio file','Ticket receipt','Actor contract'],0,'A storyboard visually plans scenes.'),
 ('What technique draws or models successive images?', ['Animation','Projection','Subtitling','Dubbing only'],0,'Animation creates movement from successive images.'),
 ('What is dialogue translated on-screen called?', ['Subtitles','Credits','Trailer','Poster'],0,'Subtitles are on-screen text.'),
 ('What is a short preview called?', ['Trailer','Intermission','Set','Premiere'],0,'A trailer previews an upcoming film.'),
 ('Which department records voices during filming?', ['Sound','Wardrobe','Catering','Transport'],0,'The sound team records audio.'),
 ('What is a close view of a face called?', ['Close-up','Long shot','Wide aerial','Establishing shot'],0,'A close-up tightly frames a subject.'),
 ('Which role plans camera lighting and composition?', ['Cinematographer','Cashier','Publicist','Screening guest'],0,'The cinematographer oversees visual photography.'),
 ('What does a film premiere mean?', ['First public showing','Final draft','Scene rehearsal','Camera repair'],0,'A premiere is an initial public showing.'),
 ('What appears at a film’s end to acknowledge contributors?', ['Credits','Map','Menu','Receipt'],0,'Credits list contributors.')]
}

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
    d.update(question=q,options=[options[i] for i in indices],correct=indices.index(correct),explanation=explain,answered={},stage='answer',deadline=t+d.get('trivia_answer_time',9.),event=None,trivia_multiplier=2 if d['trivia_round']==d['trivia_total'] else 1,trivia_eliminations={})
def trivia_start(r,t):
    d=r['data'];questions=content_packs.get_questions(r);pack=content_packs.pack_summary(r,'trivia')
    category=option(r,'trivia','category',('general','science','cricket','cinema'),'general')
    if category in TRIVIA_CATEGORIES and pack['id']!='custom':questions=TRIVIA_CATEGORIES[category]
    else:category='general'
    total=min(option(r,'trivia','questions',(5,8,12),8),len(questions));level=difficulty(r,'trivia');answer_time=option(r,'trivia','answer_seconds',(7,9,12,15),{'easy':12.,'normal':9.,'hard':7.}[level])
    d.update(deck=random.sample(questions,total),trivia_round=1,trivia_total=total,pack_id=pack['id'],pack_name=pack['name'] if category=='general' else category.title(),difficulty=level,trivia_answer_time=answer_time,trivia_streaks={p['id']:0 for p in players(r)},trivia_best_streak={p['id']:0 for p in players(r)},trivia_category=category,trivia_lifeline=config(r,'trivia').get('lifeline',True) is not False,trivia_lifeline_used=[],trivia_catchup=config(r,'trivia').get('catchup',True) is not False)
    if 'until' in r and not config(r,'trivia').get('duration'):r['until']=max(r['until'],t+total*(answer_time+2.4)+1)
    trivia_question(d,t)
def trivia_reveal(r,t):
    d=r['data']
    if d['stage']!='answer':return
    for p in players(r):
        id=p['id'];res=d['answered'].get(id)
        if res:p['score']+=res['points']
        streak=(d['trivia_streaks'].get(id,0)+1) if res and res['correct'] else 0
        d['trivia_streaks'][id]=streak;d['trivia_best_streak'][id]=max(streak,d['trivia_best_streak'].get(id,0))
    d['stage']='reveal';d['deadline']=t+2.4
def trivia_action(r,p,a,t):
    d=r['data'];pid=p['id']
    if d['stage']!='answer' or t>=d['deadline'] or pid in d['answered']:return
    if a.get('kind')=='lifeline':
        if d.get('trivia_lifeline') and pid not in d['trivia_lifeline_used']:
            d['trivia_lifeline_used'].append(pid);d['trivia_eliminations'][pid]=random.choice([i for i in range(4) if i!=d['correct']])
        return
    i=choice_of(a)
    if i is None or i==d.get('trivia_eliminations',{}).get(pid):return
    correct=i==d['correct']
    leader=max((q['score'] for q in players(r)),default=0);catchup=25 if d.get('trivia_catchup') and leader-p['score']>=180 else 0
    pts=(100+int(max(0,d['deadline']-t)*7)+min(5,d['trivia_streaks'].get(pid,0))*12+catchup)*d['trivia_multiplier'] if correct else 0
    d['answered'][pid]={'choice':i,'points':pts,'correct':correct,'catchup':catchup if correct else 0}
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
    level=difficulty(r,'mines');n={'easy':10,'normal':MINES,'hard':20}[level]
    lives=option(r,'mines','lives',(0,3,5),0)
    r['data'].update(mines=None,counts=[],revealed={},flags={},flag_modes={},safe_remaining=MC*MR-n,event=None,notice='Find safe squares. Your first reveal is safe.',complete=False,rows=MR,cols=MC,total_mines=n,mine_difficulty=level,theme=option(r,'mines','theme',('field','snow','moon'),'field'),team_lives=lives,team_lives_total=lives)
def mines_deal(d,i):
    safe={i,*mine_neighbours(i)};d['mines']=random.sample([x for x in range(MC*MR) if x not in safe],d['total_mines'])
    mine=set(d['mines']);d['counts']=[-1 if x in mine else sum(j in mine for j in mine_neighbours(x)) for x in range(MC*MR)]
def mines_finish(r):
    d=r['data']
    if d['complete']:return
    d['complete']=True
    mine=set(d['mines'] or [])
    for i,id in d['flags'].items():
        if id in r['players']:
            p=r['players'][id];p['score']=max(0,p['score']+(1 if int(i) in mine else -1))
    finish(r,'Minefield cleared' if d['safe_remaining']==0 else 'Team lives used' if d.get('team_lives_total') and d['team_lives']<=0 else 'Time up')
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
        elif k not in d['flags'] and len(d['flags'])<d['total_mines']:
            d['flags'][k]=p['id'];d['notice']=p['name']+' marked a possible mine.'
        return
    if k in d['flags']:
        # Flag owner may remove protection before the next reveal; others
        # cannot steal a flagged cell by accident.
        d['notice']='Flagged square. Its owner can unflag it.';return
    if d['mines'] is None:mines_deal(d,i)
    if d['counts'][i]==-1:
        d['revealed'][k]=p['id'];p['score']=max(0,p['score']-4)
        d['notice']=p['name']+' hit a mine! −4 points';d['event']=event(p,'mine',t,cell=i)
        if d.get('team_lives_total'):
            d['team_lives']=max(0,d['team_lives']-1)
            if d['team_lives']==0:mines_finish(r)
        return
    # BFS flood fill zeroes and their safe adjacent numbered boundary.
    q=deque([i]);n=0;cascade=[]
    while q:
        j=q.popleft();key=str(j)
        if key in d['revealed'] or key in d['flags'] or d['counts'][j]==-1:continue
        d['revealed'][key]=p['id'];n+=1;cascade.append(j)
        if d['counts'][j]==0:q.extend(mine_neighbours(j))
    d['safe_remaining']-=n;p['score']+=n
    d['notice']=p['name']+' found '+str(n)+(' safe square' if n==1 else ' safe squares')+'!'
    d['event']=event(p,'safe',t,cell=i,count=n,cascade=cascade)
    if d['safe_remaining']<=0:mines_finish(r)

# Pictionary relay. Every connected player gets one chance to draw.
def relay_round(r,t):
    d=r['data']
    while d['relay_round']<d['relay_total'] and d['order'][d['relay_round']] not in r['players']:d['relay_round']+=1
    if d['relay_round']>=d['relay_total']:finish(r,'Relay complete');return
    drawer=d['order'][d['relay_round']]
    eligible=[p['id'] for p in players(r) if p['id']!=drawer and (not d['relay_team_mode'] or p.get('team')==r['players'][drawer].get('team'))]
    d.update(drawer=drawer,word=d['words'][d['relay_round']],lines=[],guesses=[],guessed=[],relay_eligible=eligible,stage='draw',deadline=t+d.get('relay_turn_seconds',22),event=None)
def relay_start(r,t):
    d=r['data'];order=[p['id'] for p in players(r)];random.shuffle(order)
    words=content_packs.get_words(r,'relay');pack=content_packs.pack_summary(r,'relay')
    d.update(order=order,words=random.sample(words,len(order)),relay_round=0,relay_total=len(order),pack_id=pack['id'],pack_name=pack['name'],relay_team_mode=r.get('format')=='teams' and len(order)>=4,relay_hints=config(r,'relay').get('hints',True) is not False,relay_gallery=[],relay_turn_seconds=option(r,'relay','turn_seconds',(15,22,30),22),relay_one_line=config(r,'relay').get('one_line',False) is True)
    if 'until' in r:r['until']=max(r['until'],t+len(order)*(d['relay_turn_seconds']+3)+1)
    relay_round(r,t)
def normalize(s):return content_packs.normalize_word(s)
def relay_reveal(d,t):
    if d['stage']!='draw':return
    # Only previous/revealed drawings enter the gallery, downsampled for snapshots.
    lines=d['lines'];step=max(1,math.ceil(len(lines)/160))
    d.setdefault('relay_gallery',[]).append({'drawer':d['drawer'],'word':d['word'],'lines':[l[:] for l in lines[::step]],'guesses':len(d['guessed'])})
    d['relay_gallery']=d['relay_gallery'][-8:]
    d['stage']='reveal';d['deadline']=t+2.6
def relay_hint(word,remaining):
    if remaining>14:return ''
    parts=word.split();lengths=' · '.join(str(len(p)) for p in parts)
    if remaining>7:return 'Word lengths: '+lengths
    return 'Starts: '+' '.join((p[0]+'_'*(min(len(p),12)-1)) if len(p)>2 else '_'*len(p) for p in parts)
def relay_undo(d):
    # Browser sends contiguous segments rather than stroke objects. Undo the
    # latest contiguous same-style stroke, bounded to 120 segments.
    lines=d['lines']
    if not lines:return
    last=lines.pop();n=1
    while lines and n<120:
        prev=lines[-1]
        if prev[2:4]!=last[:2] or prev[4:]!=last[4:]:break
        last=lines.pop();n+=1

def relay_action(r,p,a,t):
    d=r['data']
    if d['stage']!='draw' or t>=d['deadline']:return
    if p['id']==d['drawer']:
        if a.get('clear') is True:d['lines']=[];return
        if a.get('undo') is True:relay_undo(d);return
        pts=a.get('line')
        if isinstance(pts,list) and len(pts) in (4,6) and len(d['lines'])<2200 and all(type(x) in (float,int) and math.isfinite(x) for x in pts[:4]):
            color=pts[4] if len(pts)==6 and pts[4] in PALETTE else PALETTE[0]
            width=pts[5] if len(pts)==6 and pts[5] in (3,6,12,20) else 6
            line=[clamp(x,0,W if i%2==0 else H) for i,x in enumerate(pts[:4])]+[color,width]
            if d.get('relay_one_line') and d['lines']:
                end=d['lines'][-1][2:4]
                if math.hypot(line[0]-end[0],line[1]-end[1])>8:return
                line[:2]=end
            d['lines'].append(line)
        return
    if p['id'] in d['guessed'] or p['id'] not in d['relay_eligible']:return
    guess=str(a.get('guess','')).strip()[:60]
    if not guess:return
    guess_key=normalize(guess);correct=bool(guess_key) and guess_key==normalize(d['word'])
    if correct:
        d['guessed'].append(p['id']);p['score']+=10+int(max(0,d['deadline']-t)/5)
        if d['drawer'] in r['players']:r['players'][d['drawer']]['score']+=5
        d['event']=event(p,'correct',t);d['guesses'].append({'name':p['name'],'text':'guessed correctly!'})
        if all(id in d['guessed'] or id not in r['players'] for id in d['relay_eligible']):relay_reveal(d,t)
    else:d['guesses'].append({'name':p['name'],'text':guess})
    d['guesses']=d['guesses'][-12:]
def relay_tick(r,t):
    d=r['data']
    if d['stage']=='draw' and (t>=d['deadline'] or d['drawer'] not in r['players'] or all(id in d['guessed'] or id not in r['players'] for id in d['relay_eligible'])):relay_reveal(d,t)
    elif d['stage']=='reveal' and t>=d['deadline']:
        d['relay_round']+=1;relay_round(r,t)

# Original visual timing exercise only. No soundtrack, melody or audio asset.
def pulse_start(r,t):
    d=r['data'];schedule=[t+3.5];tempo=option(r,'pulse','tempo',('slow','normal','fast'),'normal');gaps={'slow':(1.5,1.7,1.9),'normal':(1.10,1.28,1.46,1.62),'fast':(.92,1.04,1.16)}[tempo]
    while len(schedule)<16:schedule.append(schedule[-1]+random.choice(gaps))
    lanes=option(r,'pulse','lanes',(1,4),1);note_lanes=[random.randrange(lanes) for _ in schedule]
    if 'until' in r:r['until']=max(r['until'],schedule[-1]+1.2)
    level=difficulty(r,'pulse');window={'easy':[.20,.38],'normal':[.14,.30],'hard':[.10,.22]}[level]
    d.update(schedule=schedule,attempts={p['id']:{} for p in players(r)},last_tap={},feedback={},event=None,difficulty=level,pulse_window=window,pulse_combos={p['id']:0 for p in players(r)},pulse_bests={p['id']:0 for p in players(r)},notice='Tap when the shrinking ring meets the target. One attempt per beat.',pulse_lanes=lanes,pulse_tempo=tempo,note_lanes=note_lanes)
def pulse_action(r,p,a,t):
    # Direct button (kind=tap) or any valid board tap.
    if a.get('kind')!='tap' and point(a)[0] is None:return
    d=r['data'];pid=p['id']
    if t<d['schedule'][0]-.8 or t>d['schedule'][-1]+.8 or t-d['last_tap'].get(pid,-100)<.22:return
    i=min(range(len(d['schedule'])),key=lambda k:abs(t-d['schedule'][k]))
    lane=0
    if d.get('pulse_lanes',1)==4:
        lane=a.get('lane');x,y=point(a)
        if type(lane) is not int:lane=int(x//240) if x is not None and 0<=x<W and 0<=y<H else None
        if type(lane) is not int or not 0<=lane<4:return
    tried=d['attempts'].setdefault(pid,{})
    if str(i) in tried:return
    d['last_tap'][pid]=t;err=abs(t-d['schedule'][i])
    perfect,good=d['pulse_window'];pts=(10 if err<=perfect else 6 if err<=good else 0) if lane==d['note_lanes'][i] else 0
    tried[str(i)]=pts;combo=(d['pulse_combos'].get(pid,0)+1) if pts else 0
    d['pulse_combos'][pid]=combo;d['pulse_bests'][pid]=max(combo,d['pulse_bests'].get(pid,0));bonus=min(4,combo//3) if pts else 0
    p['score']+=pts+bonus
    d['feedback'][pid]=event(p,'perfect' if pts==10 else 'good' if pts else 'miss',t,points=pts+bonus,combo=combo,offset_ms=round((t-d['schedule'][i])*1000))

def pulse_tick(r,t):
    d=r['data'];window=d['pulse_window'][1]
    for p in players(r):
        tried=d['attempts'].setdefault(p['id'],{})
        for i,beat in enumerate(d['schedule']):
            if t<=beat+window:break
            if str(i) not in tried:tried[str(i)]=0;d['pulse_combos'][p['id']]=0
    if t>d['schedule'][-1]+.85:finish(r,'Pulse challenge complete')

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
        relay_reveal(r['data'],now());finish(r,'Relay complete')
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
        elimination=d.pop('trivia_eliminations',{}).get(pid);used=d.pop('trivia_lifeline_used',[])
        d['trivia_lifeline_available']=bool(d.get('trivia_lifeline') and pid not in used and pid in r['players'] and pid not in responses and d['stage']=='answer')
        if elimination is not None and d['stage']=='answer':d['trivia_eliminated']=elimination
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
        d['relay_hint']=relay_hint(d['word'],d['turn_remaining']) if d.get('relay_hints') and d['stage']=='draw' else ''
        if r['phase']=='playing':d.pop('relay_gallery',None)
        if pid!=d['drawer'] and d['stage']!='reveal' and r['phase']=='playing':d['word']=''
    elif mode=='pulse':
        schedule=d.pop('schedule');lanes=d.pop('note_lanes',[0]*len(schedule));d.pop('last_tap',None);attempts=d.pop('attempts');feedback=d.pop('feedback');i=next((i for i,b in enumerate(schedule) if t<b+d['pulse_window'][1]),len(schedule)-1)
        d['pulse_lane']=lanes[i];d['pulse_notes']=[{'lane':lanes[j],'remaining':round(schedule[j]-t,3)} for j in range(i,min(len(schedule),i+3))]
        d['pulse_remaining']=round(schedule[i]-t,3)
        d['pulse_index']=i+1;d['pulses']=len(schedule);d['pulse_attempted']=str(i) in attempts.get(pid,{})
        d['pulse_feedback']=timed_event(feedback.get(pid),t)
        d['pulse_results']={id:timed_event(e,t) for id,e in feedback.items() if timed_event(e,t)}
        combos=d.pop('pulse_combos');bests=d.pop('pulse_bests')
        d['pulse_stats']={id:{'perfect':sum(v==10 for v in tries.values()),'good':sum(v==6 for v in tries.values()),'miss':sum(v==0 for v in tries.values()),'combo':combos.get(id,0),'best':bests.get(id,0),'accuracy':round(sum(tries.values())*10/max(1,len(tries)))} for id,tries in attempts.items()}
        d['pulse_combo']=combos.get(pid,0);d['pulse_accuracy']=d['pulse_stats'].get(pid,{}).get('accuracy',0)
        d['pulse_offset_ms']=(d['pulse_feedback'] or {}).get('offset_ms')
    return d
