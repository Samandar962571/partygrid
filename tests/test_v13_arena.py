"""V13 original toy arena and stack rules; deterministic edge/pickup tests."""
from partygrid.games import arcade_arenas as a, cosmic_bumpers as b, stacking as s
from math import hypot
from copy import deepcopy

def room(mode,module,name='classic',count=4,**kw):
    players={str(i):dict(id=str(i),name='Player '+str(i),color=['#aadcee','#f5acbe','#faa153','#b0ccdd'][i%4],x=0,y=0,dx=0,dy=0,score=0,alive=True,finished=False,team=i%2) for i in range(count)}
    r=dict(mode=mode,phase='playing',format='casual',data={},until=120,players=players,game_config={mode:dict(map=name,**kw)})
    module.start(r)
    return r

def test_clash_maps_charge_and_edge_rescue():
    r=room('clash',a,'ice',powerups=False);d=r['data'];p,q=list(r['players'].values())[:2]
    assert d['map']=='ice' and d['charges']==[]
    p.update(x=420,y=270);q.update(x=500,y=270)
    for _ in range(15):a.tick(r,.1,0)
    assert p['party_charge']>=.95
    a.action(r,p,{},0)
    assert q['party_hit']>0 and p['party_charge']==0
    p.update(x=480+d['radius']-3,y=270,dx=1,party_dodge_cd=0.,party_vx=0.)
    a.action(r,p,{'kind':'dodge'},0)
    assert p['party_recovered'] and p['party_vx']<0
    p['party_dodge_cd']=0
    a.action(r,p,{'kind':'dodge'},0)
    assert p['party_vx']>=0 # no second rescue
    r=room('clash',a,'posts');assert len(r['data']['posts'])==4
    r=room('clash',a,'rotating');a.tick(r,.1,0);assert r['data']['ring_angle']>0

def test_trail_warp_and_eraser_keep_obstacles():
    r=room('trails',a,'warp');d=r['data'];p=r['players']['0']
    p.update(gx=47,gy=13,trail_dx=1,trail_dy=0,dx=0,dy=0)
    a.tick(r,.18,0)
    assert p['alive'] and p['gx']==0
    x,y=p['gx']+1,p['gy'];d['trail_items']=[{'cell':y*d['cols']+x,'kind':'eraser'}]
    trail=(y+1)*d['cols']+x;obstacle=(y+2)*d['cols']+x
    d['grid'][trail]='#eeeeee';d['grid'][obstacle]='#8b9cae'
    a.tick(r,.18,.18)
    assert p['alive'] and d['grid'][trail] is None and d['grid'][obstacle]=='#8b9cae'
    assert d['grid'][y*d['cols']+x]==p['color']
    assert not d['trail_items']
    r=room('trails',a,'city',powerups=False)
    assert '#8b9cae' in r['data']['grid'] and not r['data']['trail_items']

def test_gem_bank_scores_only_after_deposit():
    r=room('gems',a,'bank');d=r['data'];p=r['players']['0'];z=d['bank_zone']
    g=next(v for v in d['gems'] if hypot(v['x']-z['x'],v['y']-z['y'])>80)
    p.update(x=g['x'],y=g['y']);a.tick(r,.02,0)
    assert p['gem_wallet']>0 and p['score']==0
    count=p['gem_wallet'];p.update(x=z['x'],y=z['y']);a.tick(r,.02,0)
    assert p['gem_wallet']==0 and p['score']>=count

def test_bumper_gravity_well_and_paint_chain():
    r=room('bump',b,'moon');d=r['data'];p=r['players']['0'];w=d['wells'][0]
    d['bumpers']=[];p.update(x=w['x']+45,y=w['y'],vx=0.,vy=0.)
    b.tick(r,.1,0)
    assert p['vx']<0 and b._free(d,p['x'],p['y'])
    for x,y in [(100,140),(840,140),(840,420)]:
        p.update(x=x,y=y,popCooldown=0.)
        b.action(r,p,{},0)
    assert p['popChain']>=3 and p['zonePoints']>=1

def test_stack_fair_special_blocks_and_powerup_toggle():
    r=room('stack',s,'moon');d=r['data'];ps=list(r['players'].values())
    assert d['specials'] and d['speed']<s.MAPS['classic']['speed']
    for p in ps:
        lane=d['lanes'][p['id']];lane['serial']=4;s._spawn(d,lane,p)
        assert lane['active']['kind']=='glue' and 'GLUE' in p['stack_piece']
        lane['serial']=6;s._spawn(d,lane,p)
        assert lane['active']['kind']=='heavy'
    assert len({d['lanes'][p['id']]['active']['shape'] for p in ps})==1
    r=room('stack',s,'city',powerups=False);assert not r['data']['specials']
    assert all('seed' not in s.public(r,p,deepcopy(r['data'])) for p in r['players'].values())


def test_optional_rule_choices_and_hidden_preview():
    r=room('clash',a,'classic',ringSpeed='fast');assert r['data']['ring_speed']==1.4
    r=room('trails',a,'classic',trailSpeed='slow');assert r['data']['trail_speed']==1.22
    r=room('gems',a,'jungle',bankGems=True);assert r['data']['bank_mode']
    r=room('gems',a,'bank',bankGems=False);assert r['data']['bank_mode']
    r=room('stack',s,'moon',targetHeight=260,piecePreview=False)
    assert r['data']['target']==260 and not r['data']['preview']
    p=r['players']['0'];v=s.public(r,p,deepcopy(r['data']))
    assert all('next' not in lane for lane in v['lanes'].values())
    assert all('stack_next' not in q for q in s.public_players(r,deepcopy(list(r['players'].values()))))


def test_eight_player_maps_bounded_smoke():
    import random
    rng=random.Random(31)
    for mode,module,maps in [('clash',a,['ice','rotating','posts']),('trails',a,['warp','city']),('gems',a,['ruins','ice','jungle','bank']),('bump',b,['belt','moon']),('stack',s,['city','moon'])]:
        for mapid in maps:
            r=room(mode,module,mapid,count=8)
            d=r['data'];assert len(r['players'])==8
            for step in range(180):
                if r['phase']!='playing':break
                if step%8==0:
                    for p in r['players'].values():
                        p.update(dx=rng.choice([-1.,0.,1.]),dy=rng.choice([-1.,0.,1.]))
                        if step%24==0:module.action(r,p,{'kind':'drop'} if mode=='stack' else {},step/30)
                module.tick(r,1/30,step/30)
                assert len(d.get('bursts',[]))<=24 and len(d.get('effects',[]))<=28
                assert all(len(l.get('debris',[]))<=18 for l in d.get('lanes',{}).values())
