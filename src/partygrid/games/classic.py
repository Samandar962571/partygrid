"""Original arcade family: shared platform and 2D rule helpers."""
import math,random
from . import platformer
from .. import content_packs
from ..common import W,H,now,clamp,dist,point,gameplayers,end
FOODS=['tomato','cheese','lettuce','bread']
WORDS=['rocket','pizza','umbrella','cat','castle','robot','guitar','train','tree','snowman','octopus','camera']
MODES={
'color':('Color Clash',50,2,8,'Paint the floor and trigger a Splash to claim nearby tiles.','moveAction',True),
'kitchen':('Chaos Kitchen',70,2,8,'Collect ingredients and serve recipes together.','moveAction',False),
'golf':('Mini Golf Battle',120,2,8,'Aim, roll and sink your ball in the fewest shots.','tap',True),
'party':('Stickman Party',65,2,8,'Jump through a platform sprint, dodge falling tiles, and memorize a pattern.','moveAction',True),
'mystery':('Mystery Manor',75,3,8,'Collect clues and vote for the secret saboteur.','move',False),
'draw':('Draw & Decode',60,2,8,'Draw a secret word and let your friends guess.','draw',False),
'gravity':('Gravity Race',65,2,8,'Flip gravity and sprint past the obstacles.','moveAction',True),
'tag':('Bomb Tag',480,2,8,'Jump, double jump and dash across platforms. Pass the marker before a random 40–60 second countdown.','moveAction',True)}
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
def start(r):
    mode=r['mode'];d=r['data'];ps=gameplayers(r);conf=r.get('game_config',{}).get(mode,{})
    if mode=='color': d['tiles']=[None]*216;d['splashes']=[];apply_core_map(r,mode,conf)
    elif mode=='kitchen':
        d.update(items=[point(90,90,kind='tomato'),point(870,90,kind='cheese'),point(90,450,kind='lettuce'),point(870,450,kind='bread')],recipe=random.choices(FOODS,k=3),progress=0,delivered=0,combo=0,best_combo=0,order_flash=0);apply_core_map(r,mode,conf)
    elif mode=='golf':
        d.update(hole=point(855,270),walls=[dict(x=310,y=0,w=36,h=210),dict(x=560,y=325,w=36,h=215)],par=5);apply_core_map(r,mode,conf)
        for i,p in enumerate(ps):p.update(x=75,y=70+50*i)
    elif mode=='party':
        d.update(stage=0,stage_until=now()+20,coins=[],memory=[],step=0,falling=[],hazards=[]);party_stage(r,0)
    elif mode=='mystery':
        pack=content_packs.mystery_pack(r);d.update(saboteur=random.choice(ps)['id'],clues=[point(random.randint(80,880),random.randint(70,470),id=i,label=label) for i,label in enumerate(pack['clues'][:12])],votes={},voting=False,required=8,collected=0,case_title=pack['title'],case_brief=pack['brief'],pack_name=pack['name'])
    elif mode=='draw':
        drawer=random.choice([p for p in ps if p['id']!=r.get('last_drawer')] or ps)['id'];r['last_drawer']=drawer;d.update(drawer=drawer,word=random.choice(content_packs.get_words(r,'draw')),lines=[],guesses=[],guessed=[])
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
    ps=gameplayers(r);d=r['data'];mode=r['mode']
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
def timeout(r):
    if r['mode']=='mystery':resolve_mystery(r)
    else:end(r)
def action(r,p,a,t):
    mode=r['mode'];d=r['data']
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
                if content_packs.normalize_word(guess)==content_packs.normalize_word(d['word']):
                    d['guessed'].append(p['id']);p['score']+=5;r['players'][d['drawer']]['score']+=2;d['guesses'].append({'name':p['name'],'text':'guessed correctly!'})
                    if len(d['guessed'])==len(r['players'])-1:end(r,'Everyone guessed!')
                else:d['guesses'].append({'name':p['name'],'text':guess})
                d['guesses']=d['guesses'][-12:]
def public(r,p,d):
    t=now()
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
    return d
def public_players(r,players):
    if r['mode']=='mystery' and r['phase']=='playing':
        for q in players:q.pop('clues',None)
    return players
