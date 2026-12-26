"""V12 mechanics tests — authoritative rules and private view boundaries."""
from copy import deepcopy
from partygrid.games import arcade_arenas as a, party_minis as m

def room(mode, module, n=4):
    players={str(i):dict(id=str(i),name='P'+str(i),color=['#39f4fc','#ee7b95','#a5dc72','#ffcc6e'][i%4],x=0,y=0,dx=0,dy=0,score=0,alive=True,finished=False,team=i%2) for i in range(n)}
    r=dict(mode=mode,phase='playing',format='casual',data={},until=100,players=players)
    module.start(r)
    return r

def public(r,p):
    return m.public(r,p,deepcopy(r['data']))

def test_clash_dodge_absorbs_cartoon_pulse_and_cooldown():
    r=room('clash',a);p,q=list(r['players'].values())[:2]
    p.update(x=450,y=270);q.update(x=500,y=270,dx=1,dy=0)
    a.action(r,q,{'kind':'dodge'},0)
    vx=q['party_vx'];assert q['party_dodge']>0 and vx>0
    a.action(r,p,{},0)
    assert q['party_vx']==vx and p['score']==0
    a.action(r,q,{'kind':'dodge'},0);assert q['party_vx']==vx

def test_trail_shield_absorbs_one_color_tile_not_arena_edge():
    r=room('trails',a);p=r['players']['0'];d=r['data'];p['trail_shield']=True
    i=p['gy']*d['cols']+p['gx']+1;d['grid'][i]='#ffbbbb'
    a.tick(r,.18,0);assert p['alive'] and not p['trail_shield'] and d['grid'][i]==p['color']
    p.update(gx=47,gy=15,trail_dx=1,trail_dy=0,dx=0,dy=0,trail_shield=True)
    a.tick(r,.18,.18);assert not p['alive']

def test_trail_pickup_and_shrinking_arena():
    r=room('trails',a);p=r['players']['0'];d=r['data'];i=p['gy']*d['cols']+p['gx']+1
    d['trail_items']=[dict(cell=i,kind='shield')]
    a.tick(r,.18,.18);assert p['trail_shield'] and not d['trail_items']
    d['elapsed']=35;a.tick(r,.01,.19);assert d['inset']>0

def test_gem_three_pickup_combo_bonus():
    r=room('gems',a);p=r['players']['0'];d=r['data'];total=0
    for _ in range(3):
        gem=d['gems'][0];p.update(x=gem['x'],y=gem['y']);total+=gem['value'];a.tick(r,.02,0)
    assert p['gem_combo']==3 and p['score']==total+1

def test_prop_reveal_and_decoys_are_private_until_round_end():
    r=room('prop',m);d=r['data'];p=r['players'][next(iter(d['hiders']))];hunter=r['players'][d['holder']]
    for i,uid in enumerate(d['hiders']):d['hiders'][uid]=(0,17,23)[i]
    old=d['hiders'][p['id']];d['stage']=1;m.action(r,p,{},0)
    assert old in d['decoys'] and p['prop_swaps']==2
    v=public(r,hunter);assert 'decoys' not in v and 'hiders' not in v and 'reveals' not in v and 'own_prop' not in v
    d['timer']=.01;m.tick(r,.02,0)
    v=public(r,hunter);assert d['stage']==2 and v['reveals'] and 'hiders' not in v
    d['timer']=.01;m.tick(r,.02,0)
    assert d['stage']==0 and 'reveals' not in public(r,r['players'][d['holder']])

def test_freeze_nearby_rescue_progress_and_contact_grace():
    r=room('freeze',m);d=r['data'];tag=r['players'][d['tagger']]
    p,q=[x for x in r['players'].values() if x is not tag][:2]
    tag.update(x=900,y=430);p.update(x=200,y=200,frozen=True)
    q.update(x=246,y=200);m.tick(r,.1,0)
    assert p['frozen'] and 0<p['rescue']<1
    for _ in range(8):m.tick(r,.1,0)
    assert not p['frozen'] and q['score']==1 and p['freeze_grace']>0

def test_delivery_urgent_and_fragile_bonus_authoritative():
    r=room('delivery',m);p=r['players']['0'];d=r['data']
    p['parcel_kind']='urgent';p.update(x=d['depots'][p['delivery_target']]['x'],y=d['depots'][p['delivery_target']]['y'])
    m.tick(r,.02,0);assert p['delivery_has'] and p['parcel_timer']>0
    shop=d['destinations'][p['delivery_target']];p.update(x=shop['x'],y=shop['y']);m.tick(r,.02,0)
    assert p['score']==2
    p['parcel_kind']='fragile';depot=d['depots'][p['delivery_target']];p.update(x=depot['x'],y=depot['y']);m.tick(r,.02,0)
    m.action(r,p,{},0);assert not p['parcel_fragile']

def test_musical_pressure_increases_and_beat_is_server_clock():
    r=room('musical',m);d=r['data'];d.update(round=5,timer=.01)
    m.tick(r,.02,0);assert d['stage']==1 and len(d['safe'])==1 and d['beat']>0

def test_memory_one_private_peek_no_face_leak():
    r=room('memory',m);d=r['data'];p=r['players'][d['turn']];other=next(q for q in r['players'].values() if q is not p)
    m.action(r,p,{'kind':'peek'},0)
    v=public(r,p);w=public(r,other);display=public(r,dict(id='display',display=True))
    assert 'peek_card' in v and not v['peek_available'] and len([x for x in v['cards'] if x>=0])==1
    assert 'peek_card' not in w and 'peek_card' not in display and all(x==-1 for x in w['cards']+display['cards'])
    m.tick(r,1.5,0)
    m.action(r,p,{'kind':'peek'},2)
    assert 'peek_card' not in public(r,p)
