"""Original lightweight PartyGrid arenas: cartoon ring game, neon trails, gem maze."""
from math import hypot, sin, cos, pi
from random import Random, choice
import secrets

W,H=960,540
CONTROLLER_KEYS=('bank_mode','jackpot_clock')
MODES={
 'clash':('Stickman Clash',75,2,8,'Bump rivals off a shrinking ring, grab charge stars and be last in!','moveAction',True),
 'trails':('Light Trails',90,2,8,'Steer your light cycle, avoid trails and hop one tile to escape!','moveAction',True),
 'gems':('Gem Dash',65,2,8,'Dash through changing mazes, collect crystals and race for the jackpot!','moveAction',True),
}

def _ps(r): return list(r['players'].values())
def _clamp(v,a,b): return max(a,min(v,b))
def _end(r,message): r.update(phase='results',message=message,until=0)
def _team(r,p,q): return r.get('format')=='teams' and p.get('team')==q.get('team')
def _movement(p):
    x,y=p.get('dx',0),p.get('dy',0);n=max(1,hypot(x,y));return x/n,y/n

def _survivors(r, bonus=20):
    """Return true once a single player, team, or simultaneous tie survives."""
    active=[p for p in _ps(r) if p['alive']]
    team_win=r.get('format')=='teams' and active and len({p.get('team') for p in active})==1
    if len(active)>1 and not team_win: return False
    if active:
        # Keep the game's winning score consistent with the announced survivor.
        if team_win:
            winning=active[0].get('team')
            friendly=sum(p['score'] for p in _ps(r) if p.get('team')==winning)
            opposing=sum(p['score'] for p in _ps(r) if p.get('team')!=winning)
            active[0]['score']+=max(bonus,opposing-friendly+1)
            for p in active:p['finished']=True
        else:
            active[0]['score']=max(active[0]['score']+bonus,max((p['score'] for p in _ps(r) if p not in active),default=0)+1)
            active[0]['finished']=True
        if team_win:
            _end(r, f"Team {int(active[0].get('team') or 0)+1} wins!")
        else:
            _end(r,active[0]['name']+' wins!')
    else:_end(r,'What a finish! No survivors.')
    return True

def start(r):
    d=r['data'];mode=r['mode'];ps=_ps(r);conf=r.get('game_config',{}).get(mode,{});m=conf.get('map','rotation' if mode=='gems' else 'classic')
    if mode=='clash':
        if m=='random':m=choice(['classic','rapid','wide','ice','rotating','posts'])
        if m not in ('classic','rapid','wide','ice','rotating','posts'):m='classic'
        d.update(cx=480,cy=270,radius=245 if m=='wide' else 235,elapsed=0.,bursts=[],charges=[],charge_clock=7.,charge_seq=0,map=m,ring_angle=0.,ring_speed={'slow':.7,'normal':1.,'fast':1.4}.get(conf.get('ringSpeed'),1.),posts=[],powerups=conf.get('powerups',True) is not False)
        if m=='posts':d['posts']=[{'x':480+84*cos(i*pi/2),'y':270+84*sin(i*pi/2),'r':18} for i in range(4)]
        for i,p in enumerate(ps):
            a=i*2*pi/len(ps)-pi/2
            p.update(x=480+155*cos(a),y=270+155*sin(a),party_vx=0.,party_vy=0.,party_cd=0.,party_fx=0.,party_fy=1.,party_dash_left=0.,party_boost=False,party_pop=0.,party_hit=0.,party_move=False,party_dodge=0.,party_dodge_cd=0.,party_charge=0.,party_recovered=False,score=0,alive=True,finished=False)
        if d['powerups']:_charge_star(r);_charge_star(r)
    elif mode=='trails':
        cols,rows=48,27
        # Opposing, staggered start cells with a direction into the arena.
        starts=[(6,5,1,0),(41,21,-1,0),(41,5,-1,0),(6,21,1,0),(17,4,0,1),(30,22,0,-1),(30,4,0,1),(17,22,0,-1)]
        if m=='random':m=choice(['classic','pillars','cross','warp','city'])
        if m not in ('classic','pillars','cross','warp','city'):m='classic'
        d.update(cols=cols,rows=rows,grid=[None]*(cols*rows),acc=0.,steps=0,elapsed=0.,bursts=[],map=m,trail_items=[],inset=0,trail_sequence=0,trail_speed={'slow':1.22,'normal':1.,'fast':.82}.get(conf.get('trailSpeed'),1.),powerups=conf.get('powerups',True) is not False)
        obstacles=[]
        if m=='pillars':
            for bx,by in [(13,10),(34,10),(13,17),(34,17)]:
                obstacles.extend((x,y) for x in range(bx,bx+2) for y in range(by,by+3))
        elif m=='cross':
            obstacles.extend((x,13) for x in list(range(16,22))+list(range(26,32)))
            obstacles.extend((24,y) for y in list(range(6,11))+list(range(16,21)))
        elif m=='city':
            for bx,by in [(11,9),(22,7),(32,9),(11,16),(22,18),(32,16)]:
                obstacles.extend((x,y) for x in range(bx,bx+3) for y in range(by,by+2))
        for x,y in obstacles:d['grid'][y*cols+x]='#8b9cae'

        for i,p in enumerate(ps):
            gx,gy,dx,dy=starts[i];p.update(x=gx*20+10,y=gy*20+10,gx=gx,gy=gy,trail_dx=dx,trail_dy=dy,party_cd=0.,trail_hop=False,trail_shield=False,trail_color=p['color'],party_pop=0.,score=0,alive=True,finished=False)
            d['grid'][gy*cols+gx]=p['color']
        if d['powerups']:_trail_pickups(d)
    elif mode=='gems':
        # A series of offset walls makes genuine maze passages with wide gaps for touch controls.
        walls=[
            {'x':170,'y':75,'w':24,'h':235},{'x':170,'y':395,'w':24,'h':85},
            {'x':320,'y':0,'w':24,'h':140},{'x':320,'y':220,'w':24,'h':220},
            {'x':465,'y':90,'w':24,'h':155},{'x':465,'y':325,'w':24,'h':155},
            {'x':610,'y':0,'w':24,'h':195},{'x':610,'y':275,'w':24,'h':160},
            {'x':765,'y':65,'w':24,'h':190},{'x':765,'y':335,'w':24,'h':205},
            {'x':42,'y':265,'w':76,'h':24},{'x':245,'y':135,'w':75,'h':24},
            {'x':344,'y':380,'w':66,'h':24},{'x':504,'y':244,'w':106,'h':24},
            {'x':634,'y':90,'w':70,'h':24},{'x':789,'y':295,'w':108,'h':24},
        ]
        # Rotate the whole maze each time the same room plays. The mirrored maps
        # preserve corridor sizes and also mirror every starting place.
        variant=r.get('party_maze_round',0)%4;r['party_maze_round']=variant+1
        if m in ('classic','mirrored','inverted','reverse'):variant={'classic':0,'mirrored':1,'inverted':2,'reverse':3}[m]
        elif m in ('ruins','ice','jungle','bank'):variant={'ruins':0,'ice':1,'jungle':2,'bank':3}[m]
        elif m=='random':variant=choice([0,1,2,3])
        else:m='rotation'
        if variant&1:
            for b in walls:b['x']=W-b['x']-b['w']
        if variant&2:
            for b in walls:b['y']=H-b['y']-b['h']
        d.update(walls=walls,gems=[],seq=0,elapsed=0.,spawn=0.,bursts=[],variant=variant,jackpot_clock=11.,map=m,bank_mode=m=='bank' or conf.get('bankGems') is True)
        bx,by=(60 if variant&1 else 900),(270)
        d['bank_zone']={'x':bx,'y':by,'r':43} if d['bank_mode'] else None
        starts=[(60,62),(900,480),(900,62),(60,480),(257,70),(704,465),(704,155),(255,475)]
        for i,p in enumerate(ps):
            x,y=starts[i]
            if variant&1:x=W-x
            if variant&2:y=H-y
            p.update(x=x,y=y,party_cd=0.,party_dash_left=0.,party_fx=1. if i%2==0 else -1.,party_fy=0.,party_dash_dx=0.,party_dash_dy=0.,party_pop=0.,party_move=False,gem_combo=0,gem_combo_until=0.,gem_wallet=0,score=0,alive=True,finished=False)
        # A deterministic seed stored in the state lets spawn behavior remain reproducible.
        d['rng']=secrets.randbits(32)
        for _ in range(18):_spawn_gem(r)

def _trail_pickups(d):
    # Deterministic, bounded public collectables; never appear on occupied cells.
    rng=Random(157*d['trail_sequence']+97);d['trail_sequence']+=1
    inset=d['inset']
    cells=[i for i,v in enumerate(d['grid']) if v is None and inset+2<=i%d['cols']<d['cols']-inset-2 and inset+2<=i//d['cols']<d['rows']-inset-2]
    if cells:
        for k,i in enumerate(rng.sample(cells,min(3,len(cells)))):
            d['trail_items'].append(dict(cell=i,kind=('shield','boost','eraser')[k]))

def _charge_star(r):
    d=r['data'];ps=_ps(r);seq=d['charge_seq'];d['charge_seq']=seq+1
    rng=Random(seq*257+d.get('radius',235))
    for _ in range(30):
        a=rng.random()*2*pi;rad=rng.uniform(35,max(36,d['radius']-55))
        x,y=480+rad*cos(a),270+rad*sin(a)
        if any(hypot(x-q['x'],y-q['y'])<60 for q in d['charges']):continue
        if any(hypot(x-p['x'],y-p['y'])<44 for p in ps if p['alive']):continue
        d['charges'].append({'x':x,'y':y,'id':seq});return

def _decay(d,dt):
    for b in d.get('bursts',[]):b['life']-=dt
    d['bursts']=[b for b in d.get('bursts',[]) if b['life']>0]

def _fx(d,x,y,color,kind='pop',life=.55,**kw):
    d['bursts'].append(dict(x=x,y=y,color=color,kind=kind,life=life,maxlife=life,**kw))
    if len(d['bursts'])>24:del d['bursts'][:-24]

def _gem_wall(d,x,y,radius=13):
    if x<radius+8 or x>W-radius-8 or y<radius+8 or y>H-radius-8:return True
    # Rounded circle-v-box check prevents snagging when rounding a corner.
    for b in d['walls']:
        qx=_clamp(x,b['x'],b['x']+b['w']);qy=_clamp(y,b['y'],b['y']+b['h'])
        if hypot(x-qx,y-qy)<radius:return True
    return False

def _spawn_gem(r, jackpot=False):
    d=r['data'];rng=Random(d['rng']+d['seq']);ps=_ps(r)
    for _ in range(80):
        x=rng.randrange(26,W-26);y=rng.randrange(26,H-26)
        if _gem_wall(d,x,y,23):continue
        if any(hypot(x-g['x'],y-g['y'])<43 for g in d['gems']):continue
        if any(hypot(x-p['x'],y-p['y'])<36 for p in ps):continue
        d['seq']+=1
        value=7 if jackpot else 3 if rng.random()<.2 else 1
        d['gems'].append({'id':d['seq'],'x':x,'y':y,'value':value,**({'ttl':7.} if jackpot else {})})
        return
    d['seq']+=1

def tick(r,dt,t):
    d=r['data'];ps=_ps(r)
    if r['mode']=='clash':
        d['elapsed']+=dt;d['radius']=max(92 if d.get('map')=='rapid' else 100,(245 if d.get('map')=='wide' else 235)-max(0,d['elapsed']-7)*(3.1 if d.get('map')=='rapid' else 1.55 if d.get('map')=='wide' else 2.1)*d.get('ring_speed',1.))
        _decay(d,dt)
        d['charge_clock']-=dt
        if d.get('powerups',True) and len(d['charges'])<2 and d['charge_clock']<=0:
            _charge_star(r);d['charge_clock']=6.
        # Stars move inward rather than becoming unreachable as the ring shrinks.
        for g in d['charges']:
            dx,dy=g['x']-480,g['y']-270;n=hypot(dx,dy);lim=max(30,d['radius']-30)
            if n>lim:g.update(x=480+dx/n*lim,y=270+dy/n*lim)
        d['ring_angle']=d['elapsed']*.32 if d.get('map')=='rotating' else 0.
        lost=[]
        for p in ps:
            if not p['alive']:continue
            p['party_cd']=max(0,p['party_cd']-dt);p['party_pop']=max(0,p['party_pop']-dt);p['party_hit']=max(0,p['party_hit']-dt);p['party_dodge']=max(0,p['party_dodge']-dt);p['party_dodge_cd']=max(0,p['party_dodge_cd']-dt)
            dx,dy=_movement(p);p['party_move']=hypot(dx,dy)>.1
            p['party_charge']=0. if p['party_move'] or p['party_cd']>0 else min(1.,p.get('party_charge',0.)+dt*.75)
            if p['party_move']:p['party_fx'],p['party_fy']=dx,dy
            p['x']+=(dx*155+p['party_vx'])*dt;p['y']+=(dy*155+p['party_vy'])*dt
            if d.get('map')=='rotating':
                x,y=p['x']-480,p['y']-270;p['x']-=y*.32*dt;p['y']+=x*.32*dt
            friction=max(0,1-(1.65 if d.get('map')=='ice' else 3.5)*dt)
            p['party_vx']*=friction;p['party_vy']*=friction
            for b in d.get('posts',[]):
                x,y=p['x']-b['x'],p['y']-b['y'];n=hypot(x,y)
                if n<32:
                    if n<.001:x,y,n=1,0,1
                    p['x']=b['x']+x/n*32;p['y']=b['y']+y/n*32
                    p['party_vx']+=x/n*55;p['party_vy']+=y/n*55
            if hypot(p['x']-480,p['y']-270)>d['radius']+11:
                p['alive']=False;p['finished']=True;lost.append(p)
                p['x']=_clamp(p['x'],12,W-12);p['y']=_clamp(p['y'],12,H-12)
                _fx(d,p['x'],p['y'],p['color'],'out',.8)
        # Cartoon bumpers can occupy the same broad space, but visibly separate on contact.
        active=[p for p in ps if p['alive']]
        for i,p in enumerate(active):
            for q in active[i+1:]:
                x=q['x']-p['x'];y=q['y']-p['y'];n=hypot(x,y)
                if n<30:
                    if n<.01:x,y,n=1,0,1
                    k=(30-n)/2
                    p['x']-=x/n*k;p['y']-=y/n*k;q['x']+=x/n*k;q['y']+=y/n*k
        if lost:
            for p in active:p['score']+=3*len(lost)
        # Only a player without a held charge can claim a star.
        for g in list(d['charges']):
            eligible=[p for p in active if not p['party_boost']]
            if not eligible:continue
            p=min(eligible,key=lambda p:(hypot(p['x']-g['x'],p['y']-g['y']),p['id']))
            if hypot(p['x']-g['x'],p['y']-g['y'])<28:
                p['party_boost']=True;p['party_cd']=0.
                d['charges'].remove(g);_fx(d,g['x'],g['y'],'#ffd56b','charge',.7)
        _survivors(r)
    elif r['mode']=='trails':
        d['elapsed']+=dt;d['acc']+=dt;_decay(d,dt)
        d['inset']=0 if d.get('map')=='warp' else max(0,min(4,int((d['elapsed']-26)//8)))
        if d.get('powerups',True) and not d['trail_items'] and d['steps']%17==0:_trail_pickups(d)
        for p in ps:
            p['party_cd']=max(0,p['party_cd']-dt);p['party_pop']=max(0,p['party_pop']-dt)
        # Gradually faster; tick accumulator preserves equal speeds under differing server rates.
        interval=max(.088,.16-d['elapsed']*.00125)*d.get('trail_speed',1.)
        while d['acc']>=interval and r['phase']=='playing':
            d['acc']-=interval;d['steps']+=1;targets={};active=[p for p in ps if p['alive']]
            for p in active:
                dx,dy=_movement(p)
                if abs(dx)>.3 or abs(dy)>.3:
                    nx,ny=((1 if dx>0 else -1),0) if abs(dx)>=abs(dy) else (0,(1 if dy>0 else -1))
                    if (nx,ny)!=(-p['trail_dx'],-p['trail_dy']):
                        p['trail_dx'],p['trail_dy']=nx,ny
                step=2 if p['trail_hop'] else 1
                if step==2:_fx(d,p['x'],p['y'],p['color'],'hop',.4);p['party_pop']=.4
                p['trail_hop']=False
                x,y=p['gx']+step*p['trail_dx'],p['gy']+step*p['trail_dy']
                if d.get('map')=='warp':x,y=x%d['cols'],y%d['rows']
                targets[p['id']]=(x,y)
            for p in active:
                x,y=targets[p['id']]
                inset=d['inset']
                inside=inset<=x<d['cols']-inset and inset<=y<d['rows']-inset
                cell=d['grid'][y*d['cols']+x] if inside else None
                simultaneous=sum(xy==(x,y) for xy in targets.values())>1
                hit=not inside or simultaneous or cell is not None
                # Shield absorbs a single trail crossing, never a wall/head-on crash.
                if inside and not simultaneous and cell not in (None,'#8b9cae') and p.get('trail_shield'):
                    p['trail_shield']=False;hit=False
                    _fx(d,p['x'],p['y'],'#87f9ff','shield',.55)
                if hit:
                    p['alive']=False;p['finished']=True;_fx(d,p['x'],p['y'],p['color'],'out',.85)
                else:p['gx'],p['gy']=x,y;p['x']=x*20+10;p['y']=y*20+10;p['score']+=1
            for p in active:
                if p['alive']:
                    i=p['gy']*d['cols']+p['gx'];d['grid'][i]=p['color']
                    item=next((q for q in d['trail_items'] if q['cell']==i),None)
                    if item:
                        d['trail_items'].remove(item)
                        if item['kind']=='shield':p['trail_shield']=True
                        elif item['kind']=='boost':p['party_cd']=0.;p['trail_hop']=True
                        else:
                            # Local eraser only removes paint trails, not obstacle tiles or current riders.
                            occupied={q['gy']*d['cols']+q['gx'] for q in active if q['alive']}
                            for yy in range(max(0,p['gy']-2),min(d['rows'],p['gy']+3)):
                                for xx in range(max(0,p['gx']-2),min(d['cols'],p['gx']+3)):
                                    ii=yy*d['cols']+xx
                                    if ii not in occupied and d['grid'][ii]!='#8b9cae':d['grid'][ii]=None
                        _fx(d,p['x'],p['y'],'#88ebff' if item['kind']=='shield' else '#ffdd78','charge',.5)
            _survivors(r)
    elif r['mode']=='gems':
        d['elapsed']+=dt;d['spawn']+=dt;d['jackpot_clock']-=dt;_decay(d,dt)
        for g in list(d['gems']):
            if 'ttl' in g:
                g['ttl']-=dt
                if g['ttl']<=0:d['gems'].remove(g);_fx(d,g['x'],g['y'],'#ffb5ff','fade',.45)
        if d['jackpot_clock']<=0:
            _spawn_gem(r,True);d['jackpot_clock']=13.
        for p in ps:
            p['party_cd']=max(0,p['party_cd']-dt);p['party_dash_left']=max(0,p['party_dash_left']-dt);p['party_pop']=max(0,p['party_pop']-dt)
            p['gem_combo_until']=max(0,p['gem_combo_until']-dt)
            if not p['gem_combo_until']:p['gem_combo']=0
            dx,dy=_movement(p);p['party_move']=hypot(dx,dy)>.1 or p['party_dash_left']>0
            if hypot(dx,dy)>.1:p['party_fx'],p['party_fy']=dx,dy
            if p['party_dash_left']>0:
                if hypot(dx,dy)<.1:dx,dy=p['party_dash_dx'],p['party_dash_dy']
                speed=340
            else:speed=188
            # Small swept steps keep collision reliable after slow frames or long dashes.
            steps=max(1,int(dt*speed/8)+1);step=dt/steps
            for _ in range(steps):
                x,y=p['x']+dx*speed*step,p['y']+dy*speed*step
                if not _gem_wall(d,x,p['y']):p['x']=x
                if not _gem_wall(d,p['x'],y):p['y']=y
        # Collect by closest player first rather than first joined.
        for g in list(d['gems']):
            candidates=[(hypot(p['x']-g['x'],p['y']-g['y']),p['id'],p) for p in ps]
            if candidates:
                n,_,p=min(candidates,key=lambda x:(x[0],x[1]))
                if n<25:
                    d['gems'].remove(g);p['gem_combo']+=1;p['gem_combo_until']=4.5
                    value=g['value']+(1 if p['gem_combo']%3==0 else 0)
                    if d.get('bank_mode'):p['gem_wallet']+=value
                    else:p['score']+=value
                    p['party_pop']=.24;_fx(d,g['x'],g['y'],p['color'],'gem',.65,value=value)
        if d.get('bank_mode'):
            zone=d['bank_zone']
            for p in ps:
                if p['gem_wallet'] and hypot(p['x']-zone['x'],p['y']-zone['y'])<zone['r']:
                    count=p['gem_wallet'];p['score']+=count;p['gem_wallet']=0;_fx(d,zone['x'],zone['y'],p['color'],'bank',.7,value=count)
        if d['spawn']>.40 and sum('ttl' not in g for g in d['gems'])<18:
            d['spawn']=0.;_spawn_gem(r)

def action(r,p,a,t):
    if r['phase']!='playing' or not p.get('alive',True):return
    d=r['data'];mode=r['mode']
    if mode=='clash' and a.get('kind')=='dodge':
        if p['party_dodge_cd']>0:return
        dx,dy=_movement(p)
        if hypot(dx,dy)<.1:dx,dy=p['party_fx'],p['party_fy']
        # Once per round, dodge near the edge redirects the toy back inward.
        xx,yy=480-p['x'],270-p['y'];rr=hypot(xx,yy)
        if rr>d['radius']-25 and not p.get('party_recovered') and rr>0:
            dx,dy=xx/rr,yy/rr;p['party_vx']=p['party_vy']=0.;p['party_recovered']=True
            _fx(d,p['x'],p['y'],'#a5f4f1','recover',.6)
        p['party_dodge']=.38;p['party_dodge_cd']=3.2
        p['party_vx']+=dx*235;p['party_vy']+=dy*235
        _fx(d,p['x'],p['y'],p['color'],'dash',.38)
        return
    if mode=='clash' and p.get('party_cd',0)<=0:
        charged=p['party_boost'] or p.get('party_charge',0.)>=.95;p['party_boost']=False;p['party_charge']=0.
        p['party_cd']=1.45;p['party_pop']=.27
        radius=107 if charged else 80
        _fx(d,p['x'],p['y'],'#ffdc72' if charged else p['color'],'bump',.38,radius=radius)
        # Stylized toy-like air pulse. No real-world combat mechanics.
        for q in _ps(r):
            if q is p or not q['alive'] or _team(r,p,q) or q.get('party_dodge',0)>0:continue
            x=q['x']-p['x'];y=q['y']-p['y'];n=hypot(x,y)
            if n<radius:
                if n<.01:x,y,n=1,0,1
                scale=(555 if charged else 450)*(1-.3*n/radius)
                q['party_vx']+=x/n*scale;q['party_vy']+=y/n*scale
                q['party_hit']=.44;p['score']+=1
    elif mode=='trails' and p.get('party_cd',0)<=0:
        p['party_cd']=6.;p['trail_hop']=True
    elif mode=='gems' and p.get('party_cd',0)<=0:
        dx,dy=_movement(p)
        if hypot(dx,dy)<.1:dx,dy=p['party_fx'],p['party_fy']
        p['party_cd']=2.5;p['party_dash_left']=.48;p['party_dash_dx']=dx;p['party_dash_dy']=dy
        _fx(d,p['x'],p['y'],p['color'],'dash',.35)


def timeout(r):
    """Resolve by survival first if the clock runs out, then by collected points."""
    if r['mode'] in ('clash','trails'):
        ps=_ps(r);active=[p for p in ps if p['alive']]
        if active and _survivors(r):return
        if active:
            if r.get('format')=='teams':
                groups={team:sum(p.get('team')==team for p in active) for team in (0,1)}
                if groups[0]!=groups[1]:
                    winner=max(groups,key=groups.get)
                    friendly=sum(p['score'] for p in ps if p.get('team')==winner)
                    opposing=sum(p['score'] for p in ps if p.get('team')!=winner)
                    next(p for p in active if p.get('team')==winner)['score']+=max(10,opposing-friendly+1)
            else:
                # Out players cannot beat a player who survived to the finish.
                top_out=max((p['score'] for p in ps if not p['alive']),default=-1)
                low_survivor=min(p['score'] for p in active)
                if low_survivor<=top_out:
                    for p in active:p['score']+=top_out-low_survivor+1
        _end(r,'Time! Survivors and points decide.')
    else:_end(r,'Crystal rush complete! Most banked gems wins.' if r['data'].get('bank_mode') else 'Crystal rush complete! Most gems wins.')
