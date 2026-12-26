import math,random,time
from partygrid import engine as g
from partygrid.games import platformer as p
def room(n,mode):
    r=dict(mode=mode,players={},format='casual',phase='lobby',host='',data={},until=0,message='')
    for i in range(n):
        a=g.player('P'+str(i),g.COLORS[i]);r['players'][a['id']]=a
    g.start(r,mode);return r
r=room(3,'tag');ps=g.gameplayers(r);d=r['data'];t=g.now()
assert 40<=d['countdown']<=60 and 39.8<=d['boom']-t<=60
a=ps[0];p.action(r,a,{'kind':'jump'},t);assert a['jumps_left']==1 and a['vy']<0
for i in range(12):p.step(r,a,1/60,t+i/60,{})
first=a['y'];p.action(r,a,{'kind':'jump'},t+.2);assert a['jumps_left']==0;p.step(r,a,1/60,t+.22,{});assert a['y']<first
p.action(r,a,{'kind':'jump'},t+.23);assert a['jumps_left']==0
p.action(r,a,{'kind':'dash'},t+.25);assert a['dash_ready']>t and a['dash_until']>t
# Controlled transfer retains the exact original countdown.
h=next(q for q in ps if q['id']==d['holder']);other=next(q for q in ps if q is not h)
for q in ps:q.update(x=100+200*ps.index(q),y=488,vx=0,vy=0,dx=0,dy=0,dash_until=0)
other.update(x=h['x'],y=h['y']);old=d['boom'];d['immune']=t-1;p.tick_tag(r,1/60,t+.3)
assert d['holder']==other['id'] and d['boom']==old
# Elimination gives the next remaining group a new independent 40–60 seconds.
d['boom']=t+.31;p.tick_tag(r,1/60,t+.32);assert not other['alive'];assert 40<=d['countdown']<=60 and abs(d['boom']-(t+.32)-d['countdown'])<1e-6
assert d['round']==2
# Multiple independently randomized rounds exercise the requested timer range.
seen=set()
for i in range(40):q=room(2,'tag');seen.add(q['data']['countdown'])
assert len(seen)>5 and min(seen)>=40 and max(seen)<=60
# Play a complete platform sprint with human-like move/jump inputs.
r=room(2,'party');a=g.gameplayers(r)[0];t=g.now()
for i in range(60*19):
    now=t+i/60;a['dx']=1
    if a['grounded'] and ((a['checkpoint']==0 and a['x']>142) or (a['checkpoint']==1 and a['x']>368) or (a['checkpoint']==2 and a['x']>600)):p.jump(r,a,now)
    p.tick_race(r,1/60,now)
    if a['finished']:break
assert a['finished'],(a['x'],a['y'],a['checkpoint'])
print('PASS platform physics, double jump/dash, continuous timer transfer, independent 40–60 s rounds, playable full platform sprint')
