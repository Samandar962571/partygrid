"""Mechanical and privacy regression for V13 casual and quiz game upgrades."""
import time
from copy import deepcopy
from partygrid.games import party_minis as m, quiz_drawing as q

def room(mode,module,cfg=None,n=4):
    t=time.monotonic()
    ps={str(i):dict(id=str(i),name='P'+str(i),color=['#39f4fc','#ee7b95','#a5dc72','#ffcc6e'][i%4],x=0,y=0,dx=0,dy=0,score=0,alive=True,finished=False,team=i%2) for i in range(n)}
    r=dict(mode=mode,phase='playing',format='casual',game_config={mode:cfg or {}},data={},until=t+200,started=t,players=ps)
    module.start(r);return r

def view(module,r,p):return module.public(r,p,deepcopy(r['data']))

def test_trivia_host_options_original_category_and_private_lifeline():
    r=room('trivia',q,{'questions':12,'answer_seconds':15,'category':'science'})
    d=r['data'];p=r['players']['0'];other=r['players']['1'];t=r['started']
    assert d['trivia_total']==12 and d['trivia_answer_time']==15 and d['trivia_category']=='science'
    assert len({item[0] for item in d['deck']})==12
    assert view(q,r,p)['trivia_lifeline_available']
    q.action(r,p,{'kind':'lifeline'},t+1)
    v=view(q,r,p);other_view=view(q,r,other);tv=view(q,r,dict(id='tv',display=True))
    i=v['trivia_eliminated'];assert type(i) is int and i!=d['correct']
    for state in (v,other_view,tv):
        assert 'correct' not in state and 'deck' not in state and 'explanation' not in state and 'trivia_eliminations' not in state and 'trivia_lifeline_used' not in state
    assert 'trivia_eliminated' not in other_view and 'trivia_eliminated' not in tv and not tv['trivia_lifeline_available']
    q.action(r,p,{'kind':'lifeline'},t+2);assert view(q,r,p)['trivia_eliminated']==i
    q.action(r,p,{'choice':i},t+3);assert not d['answered']
    other['score']=500;q.action(r,p,{'choice':d['correct']},t+3);assert d['answered']['0']['catchup']==25
    assert view(q,r,other)['answered']=={'0':True}
    q.trivia_reveal(r,t+4);assert view(q,r,other)['correct']==d['correct'] and view(q,r,other)['answered']['0']['choice']==d['correct']
    q.trivia_tick(r,d['deadline']+.01);assert not view(q,r,p)['trivia_lifeline_available'] and 'trivia_eliminated' not in view(q,r,p)

def test_mines_optional_shared_mistake_budget_without_secret_counts():
    r=room('mines',q,{'theme':'moon','lives':3});d=r['data'];p=r['players']['0'];t=r['started']
    q.action(r,p,{'cell':0},t);assert d['team_lives']==3 and d['theme']=='moon'
    v=view(q,r,p);assert 'mines' not in v and 'counts' not in v
    assert all('count' not in c for c in v['cells'] if c['state']=='hidden')
    for i in d['mines'][:3]:q.action(r,p,{'cell':i},t+1)
    assert r['phase']=='results' and d['team_lives']==0

def test_relay_one_line_contiguous_and_viewer_privacy():
    r=room('relay',q,{'one_line':True,'turn_seconds':30});d=r['data'];t=r['started'];p=r['players'][d['drawer']];other=next(v for v in r['players'].values() if v is not p)
    assert d['deadline']==t+30 and d['relay_one_line']
    q.action(r,p,{'line':[10,20,40,50]},t+.1);q.action(r,p,{'line':[300,300,310,310]},t+.2)
    assert len(d['lines'])==1
    q.action(r,p,{'line':[43,51,60,70]},t+.3);assert len(d['lines'])==2 and d['lines'][1][:2]==[40,50]
    assert view(q,r,other)['word']=='' and view(q,r,p)['word']==d['word']

def test_pulse_four_lane_taps_server_authoritative():
    r=room('pulse',q,{'lanes':4,'tempo':'fast'});d=r['data'];p=r['players']['0'];other=r['players']['1'];t=d['schedule'][0];lane=d['note_lanes'][0]
    q.action(r,p,{'kind':'tap','lane':lane},t);assert p['score']==10
    q.action(r,p,{'kind':'tap','lane':lane},t+.1);assert p['score']==10
    q.action(r,other,{'kind':'tap','lane':(lane+1)%4},t);assert other['score']==0
    q.action(r,other,{'kind':'tap','lane':lane},t+.1);assert other['score']==0
    v=view(q,r,p);assert v['pulse_lanes']==4 and all(0<=item['lane']<4 for item in v['pulse_notes']) and 'note_lanes' not in v and 'schedule' not in v

def test_prop_map_charges_and_secret_movement_bonus():
    r=room('prop',m,{'map':'garage','hide_seconds':8,'scans':10,'decoys':False});d=r['data'];hunter=r['players'][d['holder']];p=r['players'][next(iter(d['hiders']))]
    assert d['theme']=='garage' and d['timer']==8 and d['scans_remaining']==10
    d['stage']=1;old=d['hiders'][p['id']];m.action(r,p,{},0)
    if d['hiders'][p['id']]!=old:assert d['hidden_moves'][p['id']]==1 and not d['decoys']
    for viewer in (hunter,p,dict(id='tv',display=True)):
        v=view(m,r,viewer);assert 'hiders' not in v and 'hidden_moves' not in v and 'decoys' not in v
    assert 'own_prop' not in view(m,r,hunter)
    target=d['props'][d['hiders'][p['id']]];hunter.update(x=target['x'],y=target['y']);m.action(r,hunter,{},1)
    assert d['scans_remaining']==9 and p['id'] not in d['hiders']

def test_freeze_glacier_has_authoritative_wall_collision():
    r=room('freeze',m,{'map':'glacier'});d=r['data'];p=r['players']['0'];wall=d['walls'][0]
    p.update(x=wall['x']-18,y=wall['y']+wall['h']/2,dx=1,dy=0,ice_vx=150,ice_vy=0)
    for _ in range(5):m.tick(r,.04,0)
    assert p['x']<wall['x']-15

def test_delivery_map_traffic_slowdown():
    slow=room('delivery',m,{'map':'harbour','traffic':'high'});fast=room('delivery',m,{'map':'harbour','traffic':'high'});a=slow['data'];b=fast['data'];z=a['traffic_zones'][0];a['elapsed']=3.1;b['elapsed']=.1
    p=slow['players']['0'];q2=fast['players']['0'];start=z['x']+5
    for player in (p,q2):player.update(x=start,y=z['y']+z['h']/2,dx=-1,dy=0)
    m.tick(slow,.05,0);m.tick(fast,.05,0)
    assert a['traffic_red'] and not b['traffic_red'] and abs(p['x']-start)<abs(q2['x']-start)

def test_musical_tempo_theme_and_shrinking_tile():
    r=room('musical',m,{'theme':'festival','tempo':132});d=r['data'];assert d['tempo']==132 and d['theme']=='festival'
    d.update(round=6,timer=.01);m.tick(r,.02,0);assert d['tile_radius']<58

def test_memory_six_grid_private_peek_and_click_geometry():
    r=room('memory',m,{'grid':6,'theme':'space','turn_seconds':12});d=r['data'];p=r['players'][d['turn']];other=next(v for v in r['players'].values() if v is not p)
    assert len(d['cards'])==36 and d['memory_pairs_total']==18 and d['timer']==12
    assert m._card_index({'x':243+5*79+35,'y':68+5*76+35},d)==35
    m.action(r,p,{'kind':'peek'},0);a=view(m,r,p);b=view(m,r,other)
    assert len([v for v in a['cards'] if v>=0])==1 and all(v==-1 for v in b['cards']) and 'peek_card' not in b
    m.action(r,p,{'x':243+5*79+35,'y':68+5*76+35},1);assert d['open']==[35]
