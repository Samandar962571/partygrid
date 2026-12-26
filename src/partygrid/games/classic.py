"""Original arcade family: shared platform and 2D rule helpers."""
import math,random
from . import platformer
from .. import content_packs
from ..common import W,H,now,clamp,dist,point,gameplayers,end
FOODS=['tomato','cheese','lettuce','bread']
WORDS=['rocket','pizza','umbrella','cat','castle','robot','guitar','train','tree','snowman','octopus','camera']
MODES={
'color':('Color Clash',50,2,8,'Paint the floor, collect speed/brush boosts, and Splash for more territory.','moveAction',True),
'kitchen':('Chaos Kitchen',70,2,8,'Complete timed recipes, cook orders, and keep your delivery streak alive.','moveAction',False),
'golf':('Mini Golf Battle',120,2,8,'Aim with the bounce guide, choose power and sink the ball in fewer shots.','tap',True),
'party':('Stickman Party',65,2,8,'Jump through a platform sprint, dodge falling tiles, and memorize a pattern.','moveAction',True),
'mystery':('Mystery Manor',75,3,8,'Collect clues and vote for the secret saboteur.','move',False),
'draw':('Draw & Decode',60,2,8,'Draw a secret word and let your friends guess.','draw',False),
'gravity':('Gravity Race',65,2,8,'Flip gravity, unlock checkpoints and race over speed pads.','moveAction',True),
'tag':('Bomb Tag',480,2,8,'Pass the cartoon marker before its 40–60 second countdown. Jump, dash and collect shields or frost boosts.','moveAction',True)}
CONTROLLER_KEYS={'territory','claimed','paintable','order_remaining','order_total','cook_remaining','cook_total','missed_orders','order_notice','stage_intro','stage_title','stage_rule','vote_remaining','hint_text','word_options'}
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

def _color_spawn(d,t,kind=None):
    occupied={q['tile'] for q in d.get('pickups',[])}
    blocked=set(d.get('blocked',[]));choices=[i for i in range(216) if i not in occupied and i not in blocked and 1<=i%18<=16 and 1<=i//18<=10]
    if not choices:return
    tile=random.choice(choices);kind=kind or random.choice(('speed','brush'))
    d['pickups'].append(dict(tile=tile,x=(tile%18+.5)*W/18,y=(tile//18+.5)*45,kind=kind,expires=t+16.))
def _paint(d,p,tx,ty,wide=False):
    cells=[(tx,ty)]
    if wide:cells.extend(((tx-1,ty),(tx+1,ty),(tx,ty-1),(tx,ty+1)))
    blocked=set(d.get('blocked',[]))
    for x,y in cells:
        if 0<=x<18 and 0<=y<12 and y*18+x not in blocked:d['tiles'][y*18+x]=p['id']
def _color_pickups(d,p,t):
    for q in d['pickups'][:]:
        if dist(p,q)<31:
            if q['kind']=='speed':p['speed_until']=t+5.
            else:p['brush_until']=t+4.5
            d['pickups'].remove(q)
            d['splashes'].append(dict(x=q['x'],y=q['y'],color=p['color'],time=t,kind=q['kind']))
            return
def _territory(d,ps):
    d['territory']={p['id']:d['tiles'].count(p['id']) for p in ps}
    d['paintable']=216-len(d.get('blocked',[]));d['claimed']=sum(d['territory'].values())
    for p in ps:p['score']=d['territory'][p['id']]
def _new_order(d,t):
    d.update(recipe=random.choices(FOODS,k=3),progress=0,order_deadline=t+d['order_total'],cook_until=0.,cook_owner=None)
def _kitchen_clock(r,t):
    d=r['data']
    if d.get('cook_until',0):
        if t>=d['cook_until']:
            owner=r['players'].get(d.get('cook_owner'))
            if owner:owner['score']+=2+min(3,d['combo']//3)
            d['delivered']+=1;d['order_flash']=t+1.2;d['order_notice']='Order served!'
            _new_order(d,t)
    elif t>=d['order_deadline']:
        d['missed_orders']+=1;d['combo']=0;d['order_notice']='Order expired — new ticket!'
        _new_order(d,t)
def _golf_blocked(d,x,y):
    return any(b['x']-10<x<b['x']+b['w']+10 and b['y']-10<y<b['y']+b['h']+10 for b in d['walls'])
def _golf_step(r,p,dt):
    d=r['data'];speed=math.hypot(p['vx'],p['vy'])
    # Sweep in short steps so a fast shot cannot skip a thin cartoon wall.
    n=max(1,math.ceil(speed*dt/6.));step=dt/n
    for _ in range(n):
        nx=p['x']+p['vx']*step;ny=p['y']+p['vy']*step
        if nx<15 or nx>W-15:
            p['vx']*=-.68;nx=clamp(nx,15,W-15)
        if _golf_blocked(d,nx,p['y']):
            p['vx']*=-.7;nx=p['x']
        p['x']=nx
        if ny<15 or ny>H-15:
            p['vy']*=-.68;ny=clamp(ny,15,H-15)
        if _golf_blocked(d,p['x'],ny):
            p['vy']*=-.7;ny=p['y']
        p['y']=ny
        if dist(p,d['hole'])<22 and math.hypot(p['vx'],p['vy'])<210:
            p.update(x=d['hole']['x'],y=d['hole']['y'],vx=0.,vy=0.,finished=True,score=max(1,20-p['strokes']))
            return
    damping=.95**(dt*20);p['vx']*=damping;p['vy']*=damping
    if math.hypot(p['vx'],p['vy'])<4:p['vx']=p['vy']=0.
def _gravity_setup(d,ps):
    obs=sorted(d['obstacles'],key=lambda b:b['x'])
    d['checkpoints']=[45]+[b['x']+b['w']+25 for i,b in enumerate(obs[:-1]) if i%2==1]
    if len(d['checkpoints'])<2 and obs:d['checkpoints'].append(obs[0]['x']+obs[0]['w']+25)
    d['speed_pads']=[dict(x=x+8,y=H-18 if i%2==0 else 18) for i,x in enumerate(d['checkpoints'][1:])]
    for i,p in enumerate(ps):p.update(x=45,y=480-i*5,gravity_checkpoint=0,gravity_hits=0,gravity_stun_until=0.,gravity_pad_ready=0.,speed_until=0.)
def _gravity_step(r,p,dt,t):
    d=r['data']
    if t<p.get('gravity_stun_until',0):p['vy']=0.;return
    speed=215*(1.48 if p.get('speed_until',0)>t else 1.)
    p['x']=clamp(p['x']+p['dx']*speed*dt,18,W-18)
    p['vy']=clamp(p['vy']+p['g']*750*dt,-430,430)
    p['y']=clamp(p['y']+p['vy']*dt,18,H-18)
    if p['y'] in (18,H-18):p['vy']=0.
    if any(b['x']-13<p['x']<b['x']+b['w']+13 and b['y']-13<p['y']<b['y']+b['h']+13 for b in d['obstacles']):
        cp=d['checkpoints'][p.get('gravity_checkpoint',0)]
        p.update(x=cp,y=18 if p['g']<0 else H-18,vy=0.,gravity_stun_until=t+.32,gravity_hits=p.get('gravity_hits',0)+1,speed_until=0.)
        return
    for i,x in enumerate(d['checkpoints']):
        if p['x']>=x and i>p.get('gravity_checkpoint',0):p['gravity_checkpoint']=i
    if t>=p.get('gravity_pad_ready',0):
        for pad in d['speed_pads']:
            if dist(p,pad)<27:p.update(speed_until=t+2.4,gravity_pad_ready=t+4.);break
    if p['x']>=d['finish']:p['finished']=True;p['score']=100+int(max(0,r['until']-t))
    else:p['score']=max(p['score'],int(p['x']/10))
def _begin_voting(r,t):
    d=r['data']
    if not d.get('voting') or not d.get('vote_deadline'):
        d['voting']=True;d['vote_deadline']=min(r['until'],t+20.)
def _draw_hint(d):
    if not d.get('hint_text'):
        word=str(d.get('word','')).strip()
        if word:d['hint_text']='Starts with '+word[0].upper()+' · '+str(len(word.replace(' ','')))+' letters'
def _undo_stroke(lines):
    if not lines:return
    last=lines.pop()
    # Drawing input is a stream of contiguous segments. Remove the final
    # connected stroke, stopping at a discontinuity or a change of pen style.
    while lines:
        prev=lines[-1]
        if math.hypot(prev[2]-last[0],prev[3]-last[1])>1.5 or prev[4:]!=last[4:]:break
        last=lines.pop()

def start(r):
    mode=r['mode'];d=r['data'];ps=gameplayers(r);conf=r.get('game_config',{}).get(mode,{})
    if mode=='color':
        d.update(tiles=[None]*216,splashes=[],pickups=[],color_next_pickup=now()+5.,powerups=conf.get('powerups',True) is not False);apply_core_map(r,mode,conf)
        for p in ps:p.update(speed_until=0.,brush_until=0.)
        if d['powerups']:_color_spawn(d,now(),'speed');_color_spawn(d,now(),'brush')
        _territory(d,ps)
    elif mode=='kitchen':
        d.update(items=[point(90,90,kind='tomato'),point(870,90,kind='cheese'),point(90,450,kind='lettuce'),point(870,450,kind='bread')],delivered=0,combo=0,best_combo=0,order_flash=0,order_total=24.,cook_total=2.,missed_orders=0,order_notice='Fresh order!')
        _new_order(d,now());apply_core_map(r,mode,conf)
    elif mode=='golf':
        d.update(hole=point(855,270),walls=[dict(x=310,y=0,w=36,h=210),dict(x=560,y=325,w=36,h=215)],par=5);apply_core_map(r,mode,conf)
        for i,p in enumerate(ps):p.update(x=75,y=70+50*i,shot_power=0.,shot_flash_until=0.)
    elif mode=='party':
        d.update(stage=0,stage_until=now()+20,coins=[],memory=[],step=0,falling=[],hazards=[]);party_stage(r,0)
    elif mode=='mystery':
        pack=content_packs.mystery_pack(r);d.update(saboteur=random.choice(ps)['id'],clues=[point(random.randint(80,880),random.randint(70,470),id=i,label=label) for i,label in enumerate(pack['clues'][:12])],votes={},voting=False,vote_deadline=0.,required=min(8,len(pack['clues'])),collected=0,case_title=pack['title'],case_brief=pack['brief'],pack_name=pack['name'])
    elif mode=='draw':
        drawer=random.choice([p for p in ps if p['id']!=r.get('last_drawer')] or ps)['id'];r['last_drawer']=drawer
        words=content_packs.get_words(r,'draw');choices=random.sample(words,min(3,len(words)))
        d.update(drawer=drawer,word=choices[0],word_options=choices,word_chosen=False,lines=[],guesses=[],guessed=[],hint_text='')
    elif mode=='gravity':
        d.update(obstacles=[dict(x=i*126+190,y=0 if i%2 else 355,w=32,h=185) for i in range(6)],finish=900);apply_core_map(r,mode,conf)
        _gravity_setup(d,ps)
    elif mode=='tag':platformer.start_tag(r,now())
def party_stage(r,stage):
    d=r['data'];t=now();titles=('Platform Sprint','Falling Tiles','Memory Sprint');rules=('Reach the flags in order.','Amber tiles warn before opening.','Watch the pattern, then repeat it.')
    d.update(stage=stage,stage_until=t+20,stage_intro=t+1.8,stage_title=titles[stage],stage_rule=rules[stage])
    for i,p in enumerate(gameplayers(r)):
        p.update(x=80+i*105,y=480,alive=True,finished=False,dx=0,dy=0,memory_index=0)
    if stage==0:platformer.start_race(r,now())
    if stage==1:d['events']=[];d['platforms']=[];d['fall_next']=t+1.5;d['falling']=[dict(x=x*120,y=y*108,w=120,h=108,open=False,warn=False,fall_at=0.) for y in range(5) for x in range(8)]
    if stage==2:d['memory']=[random.randrange(4) for _ in range(5)];d['show_until']=now()+4
def tick(r,dt,t):
    ps=gameplayers(r);d=r['data'];mode=r['mode']
    if mode=='tag':platformer.tick_tag(r,dt,t);return
    if mode=='party' and d['stage']==0:
        platformer.tick_race(r,dt,t)
        if t>=d['stage_until'] or all(p['finished'] for p in ps):party_stage(r,1)
        return
    if mode=='kitchen':_kitchen_clock(r,t)
    if mode=='color':
        d['pickups']=[q for q in d['pickups'] if q['expires']>t]
        if d['powerups'] and t>=d['color_next_pickup']:
            if len(d['pickups'])<3:_color_spawn(d,t)
            d['color_next_pickup']=t+5.5
    if mode=='draw' and (t-r.get('started',t)>24 or r['until']-t<28):_draw_hint(d)
    for p in ps:
        if not p['alive'] or p['finished'] or mode=='draw' or (mode=='mystery' and d['voting']):continue
        if mode=='golf':_golf_step(r,p,dt);continue
        if mode=='gravity':_gravity_step(r,p,dt,t);continue
        speed=190*(1.42 if mode=='color' and p.get('speed_until',0)>t else 1.)
        p['x']=clamp(p['x']+p['dx']*speed*dt,17,W-17);p['y']=clamp(p['y']+p['dy']*speed*dt,17,H-17)
        if mode=='color':
            _color_pickups(d,p,t)
            tx=min(17,int(p['x']/(W/18)));ty=min(11,int(p['y']/45))
            _paint(d,p,tx,ty,p.get('brush_until',0)>t)
        elif mode=='kitchen':
            if p['carry'] is None:
                for food in d['items']:
                    if dist(p,food)<33:p['carry']=food['kind']
            if p['carry'] and dist(p,point(480,270))<48 and not d.get('cook_until'):
                if p['carry']==d['recipe'][d['progress']]:
                    d['progress']+=1;d['combo']=min(9,d['combo']+1);d['best_combo']=max(d['combo'],d['best_combo']);p['score']+=1
                    if d['progress']==3:d.update(cook_until=t+d['cook_total'],cook_owner=p['id'],order_notice='Cooking!')
                    else:d['order_notice']='Ingredient ready!'
                else:d['combo']=0;d['order_notice']='Wrong ingredient — keep trying.'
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
            if d['collected']>=d['required'] or not d['clues'] or r['until']-t<20:_begin_voting(r,t)
    if mode=='color':
        d['splashes']=[v for v in d.get('splashes',[]) if t-v['time']<.85]
        _territory(d,ps)
    if mode in ('golf','gravity') and all(p['finished'] for p in ps):end(r)
    if mode=='party':
        if d['stage']==1:
            for b in d['falling']:
                if b.get('warn') and t>=b.get('fall_at',0):b.update(open=True,warn=False)
            if t>=d.get('fall_next',0):
                choices=[b for b in d['falling'] if not b['open'] and not b.get('warn')]
                if choices:random.choice(choices).update(warn=True,fall_at=t+.85)
                d['fall_next']=t+1.35
        if t>=d['stage_until']:
            if d['stage']==1:
                for p in ps:
                    if p['alive']:p['score']+=3
            if d['stage']<2:party_stage(r,d['stage']+1)
            else:end(r)
    if mode=='mystery':
        if r['until']-t<20:_begin_voting(r,t)
        if d['voting']:
            _begin_voting(r,t)
            if len(d['votes'])>=len(ps) or t>=d['vote_deadline']:resolve_mystery(r)
def resolve_mystery(r):
    d=r['data'];v=list(d['votes'].values());suspect=max(set(v),key=v.count) if v else None
    correct=suspect==d['saboteur'] and v.count(suspect)>len(r['players'])/2
    for p in gameplayers(r):p['score']=10 if (p['id']!=d['saboteur'])==correct else 0
    end(r,'Detectives caught the saboteur!' if correct else 'The saboteur escaped!')
def timeout(r):
    if r['mode']=='mystery':resolve_mystery(r)
    else:end(r)
def action(r,p,a,t):
    mode=r['mode'];d=r['data']
    if mode=='tag' or (mode=='party' and d['stage']==0):platformer.action(r,p,a,t);return
    if mode=='color' and t>=p.get('dash_ready',0):
        p['dash_ready']=t+5;tx=min(17,int(p['x']/(W/18)));ty=min(11,int(p['y']/45))
        for y in range(max(0,ty-1),min(12,ty+2)):
            for x in range(max(0,tx-1),min(18,tx+2)):
                if y*18+x not in d.get('blocked',[]):d['tiles'][y*18+x]=p['id']
        d['splashes'].append({'x':p['x'],'y':p['y'],'color':p['color'],'time':now()})
    elif mode=='gravity' and t>=p.get('gravity_stun_until',0):p['g']*=-1;p['vy']=0.
    elif mode=='kitchen':p['carry']=None
    elif mode=='golf' and math.hypot(p['vx'],p['vy'])<20:
        try:x=float(a.get('x',p['x']+200));y=float(a.get('y',p['y']))
        except (ValueError,TypeError):return
        if not math.isfinite(x) or not math.isfinite(y):return
        x=clamp(x,0,W);y=clamp(y,0,H);dx=x-p['x'];dy=y-p['y'];length=math.hypot(dx,dy)
        if length>8:
            power=clamp(length*2.7,90,720)
            if 'power' in a:
                try:explicit=float(a['power'])
                except (ValueError,TypeError):return
                if not math.isfinite(explicit):return
                power=clamp(explicit,0.,1.)*630+90
            p.update(vx=dx/length*power,vy=dy/length*power,strokes=p['strokes']+1,shot_power=round(power/720,2),shot_flash_until=t+.8)
    elif mode=='party' and d['stage']==2 and t>d['show_until']:
        i=p['memory_index']
        if i<5 and a.get('button')==d['memory'][i]:
            p['memory_index']+=1
            if p['memory_index']==5:p['finished']=True;p['score']+=5
        else:p['memory_index']=0
    elif mode=='mystery' and d['voting'] and a.get('vote') in r['players'] and p['id'] not in d['votes']:d['votes'][p['id']]=a['vote']
    elif mode=='draw':
        if p['id']==d['drawer']:
            choice=a.get('choose_word')
            if type(choice) is int and 0<=choice<len(d.get('word_options',[])) and not d['lines'] and not d['guessed']:
                d['word']=d['word_options'][choice];d['word_options']=[];d['word_chosen']=True;d['hint_text']=''
            elif a.get('undo'):_undo_stroke(d['lines'])
            elif a.get('hint') and t>=r.get('started',t)-.01:_draw_hint(d)
            elif a.get('clear'):d['lines']=[]
            elif len(d['lines'])<2000:
                pts=a.get('line')
                if isinstance(pts,list) and len(pts) in (4,6) and all(isinstance(x,(float,int)) and math.isfinite(x) for x in pts[:4]):
                    palette=['#243349','#ef6262','#f3bd31','#3aab7d','#397fe8','#9b60e5','#ffffff']
                    color=pts[4] if len(pts)==6 and pts[4] in palette else palette[0]
                    width=pts[5] if len(pts)==6 and pts[5] in (3,6,12,20) else 6
                    d['word_options']=[];d['word_chosen']=True
                    d['lines'].append([clamp(x,0,W if i%2==0 else H) for i,x in enumerate(pts[:4])]+[color,width])
        elif p['id'] not in d['guessed']:
            guess=str(a.get('guess','')).strip()[:60]
            if guess:
                if content_packs.normalize_word(guess)==content_packs.normalize_word(d['word']):
                    d['guessed'].append(p['id']);p['score']+=5;r['players'][d['drawer']]['score']+=2;d['guesses'].append({'name':p['name'],'text':'guessed correctly!'})
                    if len(d['guessed'])==len(r['players'])-1:end(r,'Everyone guessed!')
                else:d['guesses'].append({'name':p['name'],'text':guess})
                d['guesses']=d['guesses'][-12:]
def public(r,p,d):
    t=now()
    if r['mode']=='color':
        for event in d.get('splashes',[]):event['age']=t-event.pop('time')
        d.pop('color_next_pickup',None)
        for q in d.get('pickups',[]):q['expires']=max(0,round(q['expires']-t,2))
    if r['mode']=='kitchen':
        d['order_remaining']=max(0,round(d.pop('order_deadline',t)-t,2));d['cook_remaining']=max(0,round(d.pop('cook_until',0)-t,2));d.pop('cook_owner',None)
    if r['mode'] in ('tag','party'):
        for event in d.get('events',[]):event['age']=t-event.pop('time')
    if r['mode']=='mystery' and r['phase']=='playing':
        saboteur=d.pop('saboteur');d['role']='Audience' if p.get('display') or p.get('spectator') or p['id'] not in r['players'] else ('Saboteur' if saboteur==p['id'] else 'Detective');d['voted']=p['id'] in d.pop('votes');d['evidence']=list(p.get('evidence',[])) if d['role']=='Detective' else []
        d['vote_remaining']=max(0,round(d.pop('vote_deadline',0)-t,2))
    if r['mode']=='draw':
        if d['drawer']!=p['id']:
            d.pop('word_options',None)
            if r['phase']=='playing':d['word']=''
        elif r['phase']!='playing':d.pop('word_options',None)
    if r['mode']=='party' and d.get('stage')==2:
        d['memory_progress']=p.get('memory_index',0)
        if t>d.get('show_until',0):d['memory']=[]
    for key in ('boom','stage_until','show_until','order_flash','stage_intro'):
        if key in d:d[key]=max(0,round(d[key]-t,2))
    return d
def public_players(r,players):
    t=now()
    for q in players:
        for key,name in (('shield_until','shield'),('freeze_until','frozen'),('brush_until','brush_boost'),('gravity_stun_until','gravity_stun'),('shot_flash_until','shot_flash')):
            if key in q:q[name]=max(0,round(q.pop(key)-t,2))
        q.pop('gravity_pad_ready',None)
        if r['mode']=='mystery' and r['phase']=='playing':q.pop('clues',None)
    return players
