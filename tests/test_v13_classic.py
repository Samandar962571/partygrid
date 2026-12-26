"""V13 classic actual rules: bounded loop fill, stations, tournament holes, role privacy."""
from __future__ import annotations
import math
from test_v12_classic import room,tick,display
from partygrid import engine as g
from partygrid.games import classic,platformer


def test_color_v13():
    r=room('color',8,{'map':'factory','powerups':False},True);d=r['data'];p=g.gameplayers(r)[0];t=g.now();d['tiles']=[None]*216
    for x,y in [(4,4),(5,4),(6,4),(4,5),(4,6),(5,6),(6,6)]:classic._paint(d,p,x,y,t=t)
    assert d['tiles'][5*18+5] is None
    classic._paint(d,p,6,5,t=t);assert d['tiles'][5*18+5]==p['id'] and d['splashes'][-1]['kind']=='enclose'
    assert d['tiles'][0] is None
    d['tiles'][4*18+17]='last';d['_belt_at']=t;classic._color_map_tick(d,t);assert d['tiles'][4*18]=='last'
    r['until']=t+9;tick(r,t);assert d['frenzy'];p['dash_ready']=0;classic.action(r,p,{},t);assert p['dash_ready']==t+3
    assert d['claimed']<=216 and '_belt_at' not in display(r)['data']
    r=room('color',2,{'map':'portal'},True);d=r['data'];p=g.gameplayers(r)[0];t=g.now();p.update(x=d['portals'][0]['x'],y=d['portals'][0]['y']);classic._color_portal(d,p,t);assert p['x']==d['portals'][1]['x'];classic._color_portal(d,p,t+.5);assert p['x']==d['portals'][1]['x']


def test_kitchen_v13_station_flow():
    r=room('kitchen',3,{'map':'truck','difficulty':'easy'},True);d=r['data'];p=g.gameplayers(r)[0];t=g.now();assert d['order_total']==40 and len(d['kitchen_stations'])==3
    for i,food in enumerate(d['recipe']):
        p.update(x=480,y=270,carry=food,prepared=False,dx=0.,dy=0.);tick(r,t+i*.3);assert d['progress']==i
        p.update(x=480,y=142);tick(r,t+i*.3+.1);assert p['prepared']
        p.update(x=480,y=270);tick(r,t+i*.3+.2);assert d['progress']==i+1
    assert d['cook_until']>t;tick(r,d['cook_until']+.01);assert d['plate_until']>t and d['delivered']==0
    p.update(x=480,y=399);tick(r,d['plate_until']-1);assert d['delivered']==1 and d['progress']==0 and p['score']>=5


def test_golf_v13_tour_and_sand():
    r=room('golf',2,{'map':'tour'},True);d=r['data'];ps=g.gameplayers(r);t=g.now();assert d['hole_total']==3 and d['course']=='beach'
    p=ps[0];sand=d['sand'][0];p.update(x=sand['x']+45,y=sand['y']+30,vx=90.,vy=0.);classic._golf_step(r,p,.033);slow=p['vx']
    p.update(x=100,y=300,vx=90.,vy=0.);classic._golf_step(r,p,.033);assert p['vx']>slow
    for n in range(1,4):
        for p in ps:p.update(x=d['hole']['x'],y=d['hole']['y'],vx=0.,vy=0.,strokes=n)
        tick(r,t+n)
        assert ps[0]['score']==sum(20-i for i in range(1,n+1))
        if n<3:assert d['hole_number']==n+1 and not any(p['finished'] for p in ps)
    assert r['phase']=='results'


def test_party_mystery_draw_gravity_tag_v13():
    r=room('party',3,{'map':'candy'},True);d=r['data'];classic.party_stage(r,2);p=g.gameplayers(r)[0];d['memory']=[0,1,2,1,3];t=d['show_until']+.1
    for button in reversed(d['memory']):classic.action(r,p,{'button':button},t)
    assert p['finished'] and p['score']==5 and d['mirror_memory']
    r=room('mystery',4,{'map':'train','turnTime':27},True);d=r['data'];t=g.now();assert d['walls'] and all(not classic._mystery_blocked(d,p['x'],p['y']) for p in g.gameplayers(r)) and all(not classic._mystery_blocked(d,c['x'],c['y']) for c in d['clues'])
    p=g.gameplayers(r)[0];p.update(x=283,y=100,dx=1.,dy=0.);tick(r,t,.1);assert p['x']==283
    classic._begin_voting(r,t);assert math.isclose(d['vote_deadline']-t,27) and 'saboteur' not in display(r)['data']
    r=room('draw',3,shared=True);d=r['data'];d['word']='planet';p=next(p for p in g.gameplayers(r) if p['id']!=d['drawer']);classic.action(r,p,{'guess':'planer'},g.now());assert d['guesses'][-1]['text'].endswith('Almost!') and g.snapshot(r,p)['data']['word']==''
    assert not classic._close_guess('cat','bat') and not classic._close_guess('zebra','planet')
    for name in ('lab','cave','space'):
        r=room('gravity',2,{'map':name},True);d=r['data'];assert len(d['obstacles'])==5 and d['gravity_tone']==name
        for b in d['obstacles']:assert 0<b['h']<=205
    r=room('tag',3,{'map':'neon'},True);d=r['data'];p=g.gameplayers(r)[0];t=g.now();p.update(x=platformer.R,y=200,grounded=False,jumps_left=0,_wall_jump_ready=0.)
    platformer.jump(r,p,t);assert p['vx']>0 and p['vy']<0 and d['events'][-1]['kind']=='wall'
    p.update(x=d['portals'][0]['x'],y=488,grounded=True,ground_id='floor',dx=0.,dy=0.,vx=0.,vy=0.);platformer.step(r,p,.033,t,{});assert p['x']==d['portals'][1]['x'] and p['_portal_ready']>t
    assert 40<=d['countdown']<=60

def test_gravity_all_fixed_maps_reachable():
    # Uses the real flip action and tick, stops horizontally between gates to
    # wait for the opposite floor/ceiling. No teleport or direct position edits.
    for name in classic.CORE_MAPS['gravity']:
        r=room('gravity',2,{'map':name});p=g.gameplayers(r)[0];d=r['data'];t=g.now();start=t
        def wait_until(fn,dx=0.,limit=300):
            nonlocal t
            for _ in range(limit):
                if fn():return True
                p['dx']=dx;t+=.033;tick(r,t)
            return fn()
        for wall in d['obstacles']:
            assert wait_until(lambda:p['x']>=wall['x']-25,1.)
            want=-1 if wall['y']>0 else 1
            if p['g']!=want:classic.action(r,p,{},t)
            assert wait_until(lambda:p['y']<=100 if want==-1 else p['y']>=440)
            assert wait_until(lambda:p['x']>=wall['x']+wall['w']+18,1.)
        assert wait_until(lambda:p['finished'],1.) and t-start<65 and p['gravity_hits']==0,name


def test_v13_classic_native_render():
    from pathlib import Path
    import subprocess,json,os,shutil
    root=Path(__file__).resolve().parents[1]
    if not shutil.which('node') or not (root/'node_modules/@napi-rs/canvas').exists():
        assert not os.environ.get('PARTYGRID_REQUIRE_CANVAS'),'Native Canvas dependencies required'
        return
    frames=[]
    for mode,mp in [('color','portal'),('color','factory'),('kitchen','truck'),('golf','tour'),('party','candy'),('mystery','train'),('draw','paper'),('gravity','space'),('tag','neon')]:
        r=room(mode,4,{'map':mp},True)
        if mode=='party':classic.party_stage(r,2)
        frames.append(display(r))
    js=r"""
const {createCanvas}=require('@napi-rs/canvas'),fs=require('fs');
const a=require('./web/games/modern/arcade_core.js'),p=require('./web/games/modern/platform_adventures.js'),legacy=require('./web/games/legacy/classic_features.js');
const frames=JSON.parse(fs.readFileSync(0,'utf8'));
for(const S of frames)for(const low of [true,false]){globalThis.PG_EFFECT_BUDGET=!low;globalThis.PG_REDUCED_MOTION=low;const cv=createCanvas(960,540),ctx=cv.getContext('2d');(S.mode==='tag'||S.mode==='party'&&S.data.stage===0?p:a).draw(ctx,S,{},1);legacy.draw(ctx,S,{},1);if(cv.toBuffer('image/png').length<1000)throw new Error('Empty render '+S.mode)}
"""
    subprocess.run(['node','-e',js],input=json.dumps(frames),text=True,cwd=root,check=True,timeout=30)

if __name__=='__main__':
    test_color_v13();test_kitchen_v13_station_flow();test_golf_v13_tour_and_sand();test_party_mystery_draw_gravity_tag_v13();test_gravity_all_fixed_maps_reachable();test_v13_classic_native_render();print('PASS V13 classic mechanics and rendering')
