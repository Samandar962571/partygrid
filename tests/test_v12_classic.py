"""V12 classic additions: exercise real engine entry points and privacy snapshots."""
from __future__ import annotations
import json, math, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from partygrid import engine as g
from partygrid.games import classic,platformer

def room(mode,n=3,conf=None,shared=False):
    r=dict(code='TEST',host='x',phase='lobby',players={},mode=mode,data={},until=0,message='',game_config={mode:conf or {}},layout='shared' if shared else 'devices',format='casual',round_count=3)
    for i in range(n):
        p=g.player('P'+str(i),g.COLORS[i]);r['players'][p['id']]=p
    r['host']=next(iter(r['players']))
    if shared:r['display']=g.player('TV','#fff',display=True)
    g.start(r,mode);return r

def display(r):
    p=r.get('display') or g.player('TV','#fff',display=True)
    return g.snapshot(r,p)

def tick(r,t,dt=.033):
    for p in g.gameplayers(r):p['last_input']=t
    g.tick(r,dt,t)

def test_v12_classic_features():
    frames={}
    # Bomb Tag: shield blocks one pass while continuous 40–60s countdown is preserved.
    r=room('tag',3,shared=True);d=r['data'];t=g.now();ps=g.gameplayers(r)
    h=next(p for p in ps if p['id']==d['holder']);q=next(p for p in ps if p is not h);third=next(p for p in ps if p not in (h,q))
    for p in ps:p.update(x=120+ps.index(p)*235,y=488,vx=0.,vy=0.,dx=0.,dy=0.,grounded=True,ground_id='floor')
    d['pickups']=[dict(x=q['x'],y=q['y'],kind='shield',expires=t+10)];platformer.update_tag_pickups(r,t)
    assert q['shield_until']>t and not d['pickups']
    q.update(x=h['x'],y=h['y']);d['immune']=0;old=d['boom'];tick(r,t)
    assert d['holder']==h['id'] and d['boom']==old and q['shield_until']==0 and d['transfer_count']==0
    d['immune']=0;tick(r,t+.1);assert d['holder']==q['id'] and d['boom']==old
    # Frost collectible freezes nearby other mascots, blocks explicit jumps/dashes.
    q.update(x=440,y=488);h.update(x=450,y=488);third.update(x=900,y=488)
    d['pickups']=[dict(x=q['x'],y=q['y'],kind='freeze',expires=t+10)]
    # Ensure pickup belongs to q by ordering it first and not overlapping h.
    h['x']=500;platformer.update_tag_pickups(r,t+.2)
    assert h['freeze_until']>t+.2 and q['freeze_until']<=t+.2 and third['freeze_until']<=t+.2
    h.update(dx=1.,dy=-1.,vx=0.,vy=0.)
    x,y=h['x'],h['y'];platformer.action(r,h,{'kind':'dash'},t+.3);platformer.step(r,h,.033,t+.3,{})
    assert h['x']==x and h['y']==y and h['dash_until']==0
    # Vertical lift carries a frozen or normal grounded passenger along the y-axis.
    b=next(p for p in d['platforms'] if p.get('axis')=='y')
    h.update(x=b['x']+b['w']/2,y=b['y']-platformer.R,grounded=True,ground_id=b['id'],dx=0,dy=0,freeze_until=t+.5)
    shift=platformer.update_platforms(d,t+1.0)
    # Force a still-active frost timer and isolate carry exactly.
    h['freeze_until']=t+2;y=h['y'];platformer.step(r,h,.033,t+1.0,shift);assert abs(h['y']-y-shift[b['id']][1])<1e-6
    q['shield_until']=g.now()+6;h['freeze_until']=g.now()+1
    d['pickups']=[dict(x=250,y=370,kind='shield',expires=t+15),dict(x=700,y=240,kind='freeze',expires=t+15)]
    frames['tag']=display(r);assert any(p.get('shield',0)>0 for p in frames['tag']['players'])
    assert all('shield_until' not in p and 'freeze_until' not in p for p in frames['tag']['players'])
    assert 40<=d['countdown']<=60

    # Color Clash: real pickup effects change movement/owned tiles, and territory counts agree.
    r=room('color',3,shared=True);d=r['data'];ps=g.gameplayers(r);p=ps[0];t=g.now()
    p.update(x=480,y=270,dx=0,dy=0);d['tiles']=[None]*216
    d['pickups']=[dict(tile=117,x=480,y=270,kind='brush',expires=t+10)]
    tick(r,t);assert p['brush_until']>t and p['score']>=5
    assert d['territory'][p['id']]==d['tiles'].count(p['id']) and d['claimed']==sum(d['territory'].values())
    p.update(x=240,y=270,dx=1,dy=0);d['pickups']=[dict(tile=111,x=240,y=270,kind='speed',expires=t+10)]
    tick(r,t+.04);assert p['speed_until']>t+.04
    x=p['x'];tick(r,t+.08,.05);assert p['x']-x>190*.05
    frames['color']=display(r)
    r2=room('color',2,{'powerups':False});assert not r2['data']['pickups']

    # Kitchen: timed ticket expiration and cooking before delivery/combo credit.
    r=room('kitchen',3,shared=True);d=r['data'];p=g.gameplayers(r)[0];t=g.now()
    d.update(progress=1,combo=5,order_deadline=t-.01)
    tick(r,t);assert d['missed_orders']==1 and d['progress']==0 and d['combo']==0
    recipe=list(d['recipe'])
    for i,food in enumerate(recipe):p.update(x=480,y=270,carry=food,dx=0,dy=0);tick(r,t+.04*(i+1))
    assert d['progress']==3 and d['cook_until']>t and d['delivered']==0
    frames['kitchen']=display(r);assert frames['kitchen']['data']['cook_remaining']>0
    tick(r,d['cook_until']+.01);assert d['delivered']==1 and d['progress']==0 and not d['cook_until'] and p['score']>=5

    # Golf: a high-power shot cannot tunnel past a 36px wall.
    r=room('golf',2,shared=True);d=r['data'];p=g.gameplayers(r)[0];t=g.now()
    p.update(x=270,y=170,vx=0.,vy=0.);g.action(r,p,{'x':920,'y':170,'power':1.})
    assert p['strokes']==1 and p['shot_power']==1.
    tick(r,t+.01,.1);assert p['x']<310 and p['vx']<0
    p.update(vx=0.,vy=0.,cursor_visible=True,cursor_x=910,cursor_y=190)
    frames['golf']=display(r)

    # Gravity: reach checkpoints, earn speed, and rebound to the saved checkpoint.
    r=room('gravity',3,shared=True);d=r['data'];p=g.gameplayers(r)[0];t=g.now()
    assert len(d['checkpoints'])>=2 and d['speed_pads']
    cp=d['checkpoints'][1];p.update(x=cp+1,y=522,g=1,vy=0.,dx=0.,dy=0.)
    tick(r,t);assert p['gravity_checkpoint']>=1
    pad=d['speed_pads'][0];p.update(x=pad['x'],y=pad['y'],g=-1 if pad['y']<100 else 1,vy=0.)
    tick(r,t+.04);assert p['speed_until']>t+.04
    wall=d['obstacles'][0];p.update(x=wall['x']+15,y=wall['y']+30,dx=0.,dy=0.,vy=0.)
    tick(r,t+.08);assert p['gravity_hits']==1 and p['x']==d['checkpoints'][p['gravity_checkpoint']]
    frames['gravity']=display(r)

    # Stickman Party: warning precedes an actually opening tile, stage intro snapshots.
    r=room('party',3,shared=True);t=g.now();classic.party_stage(r,1);d=r['data'];d['fall_next']=t
    tick(r,t+.01);warning=next(b for b in d['falling'] if b['warn'])
    assert not warning['open'];frames['party']=display(r);assert frames['party']['data']['stage_intro']>0
    tick(r,warning['fall_at']+.02);assert warning['open'] and not warning['warn']
    # Platform sprint scene for new stage/checkpoint HUD.
    classic.party_stage(r,0);frames['party_sprint']=display(r)

    # Mystery Manor: hidden role remains private to players, spectators see Audience,
    # and early voting has a real deadline.
    r=room('mystery',3,shared=True);d=r['data'];t=g.now()
    obs=g.player('Observer','#fff');obs['spectator']=True
    a=g.snapshot(r,obs);assert a['data']['role']=='Audience' and 'saboteur' not in a['data'] and 'votes' not in a['data']
    d['collected']=d['required'];tick(r,t);assert d['voting'] and d['vote_deadline']>t
    frames['mystery']=display(r);assert frames['mystery']['data']['vote_remaining']>0 and frames['mystery']['data']['role']=='Audience'
    tick(r,d['vote_deadline']+.01);assert r['phase']=='results'

    # Draw & Decode: word options are drawer-only, non-drawers cannot switch the
    # word; a connected ink stroke can be undone, and a public hint reveals no word.
    r=room('draw',3,shared=True);d=r['data'];drawer=r['players'][d['drawer']];other=next(q for q in g.gameplayers(r) if q is not drawer)
    choices=list(d['word_options']);assert len(choices)==3
    assert g.snapshot(r,drawer)['data']['word_options']==choices
    assert 'word_options' not in g.snapshot(r,other)['data'] and g.snapshot(r,other)['data']['word']==''
    assert 'word_options' not in display(r)['data'] and display(r)['data']['word']==''
    g.action(r,other,{'choose_word':2});assert d['word']==choices[0]
    g.action(r,drawer,{'choose_word':2});assert d['word']==choices[2] and not d['word_options']
    for seg in ([20,40,50,60],[50,60,80,90],[130,120,170,170]):g.action(r,drawer,{'line':seg})
    assert len(d['lines'])==3;g.action(r,drawer,{'undo':True});assert len(d['lines'])==2
    g.action(r,drawer,{'hint':True});assert d['hint_text'] and g.snapshot(r,other)['data']['word']==''
    frames['draw']=display(r)
    g.action(r,drawer,{'undo':True});assert not d['lines']

    print('PASS V12 classic: shield block/no countdown reset, frost and vertical lift, color boosts/territory, cooking/expiry, swept golf, gravity checkpoint/pad, tile warning/stage, role privacy/vote deadline, private word choice/undo/hint.')

if __name__=="__main__":test_v12_classic_features()
